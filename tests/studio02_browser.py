import base64
import functools
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlencode, urlsplit

from PIL import Image
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASELINE = "48de0705ae0efc1f994c019207f3e5d5672474ae"
PREVIOUS = "406c5b3fcdaf3424f547d4b1abbc0726bc4e127f"
KEY = "bakery_studio_pwa_state_v1"
WORKER = "https://worker.staging.example.invalid"
CATALOG = "https://catalog.staging.example.invalid"
GEMINI = "https://gemini.staging.example.invalid"
SUPABASE = "https://fixture.supabase.co"
ONLINE_DEFAULT = '{"mode":"disabled"}'
ASSETS = (
    "index.html", "sw.js", "manifest.json", "icon-192.png", "icon-512.png",
    "Panduan Penggunaan Cake & Bakery Preneur Studio.pdf",
)


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def serve(root):
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=root))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, f"http://127.0.0.1:{server.server_port}"


def stage_config(site, **overrides):
    return {
        "mode": "staging", "appOrigin": site, "workerOrigin": WORKER,
        "catalogOrigin": CATALOG, "geminiOrigin": GEMINI,
        "supabaseProjectOrigin": SUPABASE, **overrides,
    }


def populate(root, ref=None, config=None):
    for asset in ASSETS:
        content = (ROOT / asset).read_bytes() if ref is None else subprocess.check_output(
            ["git", "show", f"{ref}:{asset}"], cwd=ROOT
        )
        path = root / asset
        if asset == "index.html" and config is not None:
            content = inject_config(content.decode(), config).encode()
        revision_time = int(path.stat().st_mtime) + 1 if path.exists() else 1700000000
        path.write_bytes(content)
        os.utime(path, (revision_time, revision_time))


def inject_config(document, config):
    assert ONLINE_DEFAULT in document
    return document.replace(ONLINE_DEFAULT, json.dumps(config), 1)


def public_fixture_key():
    claims = base64.urlsafe_b64encode(b'{"role":"anon"}').decode().rstrip("=")
    return f"fixture.{claims}.fixture"


def navigator(page, tab):
    page.locator(f".nav-btn[data-tab={tab}]:visible, .mobile-nav button[data-tab={tab}]:visible").click()
    expect(page.locator(f"#tab-{tab}")).to_be_visible()


def hit(scope, name):
    scope.get_by_role("button", name=name).click()


def status(page, value):
    expect(page.locator("#toast")).to_contain_text(value)


def snapshot(page):
    return page.evaluate("(key) => JSON.parse(localStorage.getItem(key))", KEY)


def write_fixture(page, data):
    page.evaluate("([key, data]) => localStorage.setItem(key, JSON.stringify(data))", [KEY, data])


def import_fixture(page, data):
    page.locator('input[accept=".json"]').set_input_files({
        "name": "fixture.json", "mimeType": "application/json", "buffer": json.dumps(data).encode()
    })


def download_backup(page, scope, button):
    with page.expect_download() as event:
        hit(scope, button)
    download = event.value
    return download.suggested_filename, json.loads(download.path().read_text())


def sw_ready(page):
    page.wait_for_function("navigator.serviceWorker.controller !== null")


class Studio02(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server, cls.site = serve(ROOT)
        cls.manager = sync_playwright().start()
        cls.browser = cls.manager.chromium.launch(executable_path=shutil.which("chromium"))

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.manager.stop()
        cls.server.shutdown()
        cls.server.server_close()

    def context(self, site=None, external=None, config=None, **options):
        site = site or self.site
        context = self.browser.new_context(**options)
        def cleanup():
            context.unroute_all(behavior="ignoreErrors")
            context.close()

        self.addCleanup(cleanup)

        def route(request):
            if request.request.url.startswith(site + "/"):
                path = urlsplit(request.request.url).path
                if config is not None and path in ("/", "/index.html"):
                    response = request.fetch()
                    request.fulfill(response=response, body=inject_config(response.text(), config))
                else:
                    request.continue_()
            elif external:
                external(request)
            else:
                request.abort()

        context.route("**/*", route)
        return context

    def page(self, context, site=None, accept_dialogs=True):
        site = site or self.site
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        self.addCleanup(lambda: self.assertEqual(errors, [], "Uncaught browser exception"))
        if accept_dialogs:
            page.on("dialog", lambda dialog: dialog.accept())
        self.assertTrue(page.goto(site + "/").ok)
        return page

    def test_legacy_recovery_checkout_publish_and_rollback(self):
        with tempfile.TemporaryDirectory() as temp:
            fixture_dir = Path(temp)
            populate(fixture_dir, BASELINE)
            server, site = serve(fixture_dir)
            try:
                published = []
                opened = []

                def mock_publication(route):
                    if route.request.url == WORKER + "/catalog/publish":
                        payload = route.request.post_data_json
                        published.append(payload["payload"]["products"])
                        slug = payload["slug"]
                        route.fulfill(json={"slug": slug, "url": CATALOG + "/" + slug})
                    else:
                        route.abort()

                ctx = self.context(site, mock_publication, accept_downloads=True)
                page = self.page(ctx, site)
                sw_ready(page)
                navigator(page, "brand")
                page.locator("#brandName").fill("Toko Migrasi")
                hit(page, "Simpan Profil Brand")
                data = snapshot(page)
                photo = "data:image/png;base64," + base64.b64encode((ROOT / "icon-192.png").read_bytes()).decode()
                data["products"][0].update(price=-250, image=photo)
                assert data["products"][0]["id"] in data["catalogs"][0]["productIds"]
                data["settings"].update(geminiKey="fixture-source-value", licenseKey="fixture-source-license",
                                        sbKey="fixture-source-cloud")
                write_fixture(page, data)
                navigator(page, "settings")
                # Force the legacy UI to read the fixture before exporting it.
                page.reload()
                navigator(page, "settings")
                _, legacy = download_backup(page, page, "Export Backup JSON")
                self.assertEqual(data["products"], legacy["products"])

                page.evaluate("caches.open('studio02-cache-terpisah')")
                self.update_worker(page, fixture_dir, "v7", config=stage_config(site))
                self.assertTrue(page.evaluate("caches.keys().then(keys => keys.includes('studio02-cache-terpisah'))"))
                ctx.set_offline(True)
                self.assertTrue(page.goto(site + "/index.html?legacy=1").ok)
                self.assertEqual(snapshot(page), data)
                ctx.set_offline(False)
                page.on("popup", lambda popup: opened.append(popup))
                navigator(page, "products")
                expect(page.locator("#productGrid")).to_contain_text("Harga perlu diperbaiki")
                legacy_card = page.locator(".prod-card").filter(has_text=data["products"][0]["name"])
                hit(legacy_card, "Edit")
                expect(page.locator("#prodPrice")).to_have_value("-250")
                expect(page.locator("#prodPriceWarning")).to_be_visible()
                page.locator("#modalProduct .close-x").click()

                navigator(page, "catalogs")
                card = page.locator("#catalogList .card").first
                hit(card, "Preview")
                preview = page.locator("#modalCatalogPreview")
                bad_item = preview.locator(".prod-card").filter(has_text=data["products"][0]["name"])
                expect(bad_item).to_contain_text("Belum dapat dipesan")
                expect(bad_item.get_by_role("button", name="+ Keranjang")).to_have_count(0)
                expect(bad_item.get_by_role("link", name="Pesan WA")).to_have_count(0)
                preview.locator(".close-x").click()
                hit(card, "Publikasikan Link")
                status(page, "Perbaiki harga produk")
                self.assertEqual(published, [])
                self.assertEqual(opened, [])

                navigator(page, "settings")
                name, recovery = download_backup(page, page, "Export Backup JSON")
                self.assertIn("pemulihan", name)
                self.assertEqual(recovery["products"], data["products"])
                self.assertNotIn("settings", recovery)
                self.assertNotIn("fixture-source", json.dumps(recovery))
                page.locator("#geminiKeyInput").fill("fixture-destination-value")
                hit(page, "Simpan API Key")
                status(page, "tersimpan")
                for source in (legacy, recovery):
                    import_fixture(page, source)
                    modal = page.locator("#modalRestore")
                    expect(page.locator("#confirmRestore")).to_be_disabled()
                    _, before = download_backup(page, modal, "Unduh Cadangan Sebelum Pulihkan")
                    self.assertEqual(before["products"], data["products"])
                    hit(modal, "Pulihkan Data")
                    status(page, "Perbaiki harga yang ditandai")
                    migrated = snapshot(page)
                    self.assertTrue(migrated["settings"]["geminiKey"] == "fixture-destination-value")
                    for key in ("products", "catalogs", "brand", "proposals", "categories"):
                        self.assertEqual(migrated[key], data[key], key)

                navigator(page, "products")
                hit(legacy_card, "Edit")
                page.locator("#prodPrice").fill("27500")
                hit(page.locator("#modalProduct"), "Simpan Produk")
                status(page, "berhasil disimpan")
                navigator(page, "catalogs")
                hit(card, "Publikasikan Link")
                status(page, "Katalog online aktif")
                self.assertEqual(published[0][0]["price"], 27500)
                fixed = snapshot(page)

                self.update_worker(page, fixture_dir, "v6", PREVIOUS)
                ctx.set_offline(True)
                self.assertTrue(page.goto(site + "/").ok)
                self.assertEqual(snapshot(page), fixed)
                navigator(page, "products")
                expect(legacy_card).to_contain_text("Rp 27.500")
                self.assertEqual(legacy_card.locator("img").get_attribute("src"), photo)
                ctx.set_offline(False)
                navigator(page, "brand")
                page.locator("#brandName").fill("Perubahan saat rollback")
                hit(page, "Simpan Profil Brand")
                status(page, "berhasil disimpan")

                self.update_worker(page, fixture_dir, "v7")
                page.reload()
                navigator(page, "brand")
                expect(page.locator("#brandName")).to_have_value("Perubahan saat rollback")
                page.locator("#brandName").fill("Perubahan setelah upgrade ulang")
                hit(page, "Simpan Profil Brand")
                status(page, "berhasil disimpan")
                self.assertEqual(snapshot(page)["brand"]["name"], "Perubahan setelah upgrade ulang")
            finally:
                server.shutdown()
                server.server_close()

    def update_worker(self, page, fixture_dir, cache_version, ref=None, config=None):
        page.evaluate("""() => {
            window.studioControllerChanged = false;
            navigator.serviceWorker.addEventListener('controllerchange', () => {
                window.studioControllerChanged = true;
            }, {once: true});
        }""")
        populate(fixture_dir, ref, config)
        page.evaluate("navigator.serviceWorker.getRegistration().then(reg => reg.update())")
        page.wait_for_function("window.studioControllerChanged")
        cache = "bakery-studio-pwa-" + cache_version
        page.wait_for_function("(name) => caches.keys().then(keys => keys.includes(name))", arg=cache)

    def test_input_restore_and_public_links(self):
        ctx = self.context(accept_downloads=True)
        p = self.page(ctx)
        navigator(p, "brand")
        name = "O'Neil & Toko <Contoh>"
        p.locator("#brandName").fill(name)
        wa = p.locator("#brandWa")
        wa.fill("123")
        hit(p, "Simpan Profil Brand")
        status(p, "Nomor WhatsApp tidak valid")
        wa.fill("0812-3456-7890")
        p.locator("#brandGofood").fill("https://gofood.link.example.invalid/audit")
        p.locator("#brandShowGofood").check()
        hit(p, "Simpan Profil Brand")
        status(p, "HTTPS resmi GoFood")
        for bad in ("ftp://gofood.link/a", "https://gofood.link:8443/a", "https://gofood.link/a?token=fixture"):
            p.locator("#brandGofood").fill(bad)
            hit(p, "Simpan Profil Brand")
            status(p, "HTTPS resmi GoFood")

        for field, toggle, url in (
            ("brandGofood", "brandShowGofood", "https://gofood.link/a/audit"),
            ("brandGrabfood", "brandShowGrabfood", "https://food.grab.com/id/id/restaurant/audit"),
            ("brandShopeefood", "brandShowShopeefood", "https://shopee.co.id/universal-link/now-food/audit"),
            ("brandIg", "brandShowIg", "@toko.audit"),
            ("brandFb", "brandShowFb", "facebook.com/audit"),
            ("brandTt", "brandShowTt", "@toko-audit"),
        ):
            p.locator("#" + field).fill(url)
            p.locator("#" + toggle).check()
        hit(p, "Simpan Profil Brand")
        status(p, "berhasil disimpan")
        expect(wa).to_have_value("6281234567890")
        wa.fill("+44 (20) 7946 0958")
        hit(p, "Simpan Profil Brand")
        status(p, "berhasil disimpan")
        expect(wa).to_have_value("442079460958")

        navigator(p, "catalogs")
        hit(p.locator("#catalogList"), "Preview")
        preview = p.locator("#modalCatalogPreview")
        expect(preview.get_by_role("heading", name=name)).to_be_visible()
        self.assertEqual(preview.locator("contoh").count(), 0)
        for label in ("GoFood", "GrabFood", "ShopeeFood", "Instagram", "Facebook", "TikTok"):
            expect(preview.get_by_role("link", name=label)).to_be_visible()
        self.assertIn("wa.me/442079460958", preview.get_by_role("link", name="Konsultasi Admin").get_attribute("href"))
        preview.locator(".close-x").click()

        navigator(p, "settings")
        valid = snapshot(p)
        malformed = json.loads(json.dumps(valid))
        malformed["catalogs"][0]["layout"] = "unknown-layout"
        import_fixture(p, malformed)
        status(p, "File cadangan tidak valid")
        self.assertEqual(snapshot(p), valid)

        valid["brand"]["gofoodUrl"] = "https://gofood.link/a?token=fixture-private-value"
        valid["brand"]["grabfoodUrl"] = "ftp://food.grab.com/a"
        valid["products"][0]["image"] = "https://example.invalid/not-a-local-image.png"
        write_fixture(p, valid)
        p.reload()
        navigator(p, "settings")
        _, exported = download_backup(p, p, "Export Backup JSON")
        self.assertNotIn("fixture-private-value", json.dumps(exported))
        self.assertEqual(exported["products"][0]["image"], valid["products"][0]["image"])
        navigator(p, "catalogs")
        hit(p.locator("#catalogList"), "Preview")
        expect(preview.get_by_role("link", name="GoFood")).to_have_count(0)
        expect(preview.get_by_role("link", name="GrabFood")).to_have_count(0)
        try:
            self.assertTrue(preview.locator("img").evaluate_all(
                "(images) => images.every(img => !img.src.includes('example.invalid'))"
            ))
        finally:
            preview.locator(".close-x").click()
        write_fixture(p, malformed)
        p.reload()
        status(p, "Data lama di browser tidak dapat dibaca")
        self.assertEqual(snapshot(p), malformed)

    def test_ai_draft_privacy_editor_and_errors(self):
        requests = []

        def mock_ai(route):
            if route.request.url.startswith(GEMINI + "/"):
                requests.append(route)
            else:
                route.abort()

        ctx = self.context(external=mock_ai, config=stage_config(self.site), service_workers="block")
        p = self.page(ctx)
        navigator(p, "settings")
        p.locator("#geminiKeyInput").fill("fixture-ai-access")
        hit(p, "Simpan API Key")
        status(p, "tersimpan")
        navigator(p, "proposals")
        hit(p, "+ Buat Proposal Baru")
        p.locator("#propClient").fill("PENERIMA SINTETIS PRIVAT")
        p.locator("#propTitle").fill("JUDUL SINTETIS PRIVAT")
        template = p.locator("#propSectionsEditor textarea").first
        template.fill("Salinan manual")

        def respond(content):
            pending = requests.pop(0)
            prompt = pending.request.post_data_json["contents"][0]["parts"][0]["text"]
            self.assertTrue(all(private not in prompt for private in ("PENERIMA SINTETIS", "JUDUL SINTETIS", "Salinan manual")))
            pending.fulfill(json={"candidates": [{"content": {"parts": [{"text": content}]}}]})

        hit(p, "Susun Bab dengan AI")
        p.wait_for_timeout(100)
        template.fill("Suntingan manual saat menunggu")
        respond('[{"title":"Bab sintetis","body":"Draf AI untuk ditinjau"}]')
        panel = p.locator("#proposalAiPreview")
        expect(panel).to_contain_text("Draf AI untuk ditinjau")
        expect(template).to_have_value("Suntingan manual saat menunggu")
        hit(panel, "Abaikan hasil AI")
        expect(panel).not_to_be_visible()
        expect(template).to_have_value("Suntingan manual saat menunggu")

        hit(p, "Susun Bab dengan AI")
        p.wait_for_timeout(100)
        respond('[{"title":"Bab sintetis","body":"Draf kedua"}]')
        expect(panel).to_contain_text("Draf kedua")
        hit(panel, "Terapkan hasil AI")
        expect(template).to_have_value("Draf kedua")
        for invalid, message in ((" ", "tidak mengembalikan draf"), ("{rusak", "format tidak valid")):
            hit(p, "Susun Bab dengan AI")
            p.wait_for_timeout(100)
            respond(invalid)
            status(p, message)
            expect(template).to_have_value("Draf kedua")

        hit(p, "Susun Bab dengan AI")
        p.wait_for_timeout(100)
        requests.pop(0).abort()
        status(p, "AI belum bisa digunakan")
        p.clock.install()
        hit(p, "Susun Bab dengan AI")
        p.wait_for_timeout(100)
        p.clock.fast_forward(16000)
        status(p, "tidak merespons tepat waktu")
        requests.pop(0).abort()
        hit(p, "Pakai Template")
        expect(template).not_to_have_value("")

        hit(p, "Susun Bab dengan AI")
        p.wait_for_timeout(100)
        pending = requests.pop(0)
        p.locator("#modalProposal .close-x").click()
        hit(p, "+ Buat Proposal Baru")
        pending.fulfill(json={"candidates": [{"content": {"parts": [{"text": "[]"}]}}]})
        expect(panel).not_to_be_visible()
        expect(template).to_have_value("")

    def test_oauth_callback_requires_local_intent(self):
        ctx = self.context(config=stage_config(self.site), service_workers="block")
        page = self.page(ctx)
        config = {"supabase_connected": "1", "sb_url": SUPABASE, "sb_key": public_fixture_key()}
        url = self.site + "/#" + urlencode(config)
        page.goto(url)
        page.reload()
        status(page, "Konfigurasi Supabase belum disimpan")
        self.assertIsNone(snapshot(page))
        def set_intent():
            page.evaluate("""([workerOrigin, projectOrigin]) => {
                sessionStorage.setItem('bakery_studio_supabase_sign_in',
                    JSON.stringify({started: Date.now(), workerOrigin, projectOrigin}));
            }""", [WORKER, SUPABASE])

        set_intent()
        wrong_project = {**config, "sb_url": "https://other.supabase.co"}
        page.goto(self.site + "/#" + urlencode(wrong_project))
        page.reload()
        status(page, "Konfigurasi Supabase belum disimpan")
        self.assertIsNone(snapshot(page))
        set_intent()
        page.goto(url)
        page.reload()
        status(page, "Konfigurasi Supabase tersimpan")
        self.assertTrue(snapshot(page)["settings"]["sbUrl"] == "https://fixture.supabase.co")
        self.assertNotIn("#", page.url)

    def test_default_build_does_not_contact_remote_services(self):
        requests = []

        def observe(route):
            requests.append(route.request.url)
            route.abort()

        ctx = self.context(external=observe, service_workers="block")
        p = self.page(ctx)
        navigator(p, "settings")
        expect(p.locator("#onlineStatus")).to_contain_text("Layanan jarak jauh dijeda")
        hit(p, "Aktifkan Kuota AI Bonus")
        status(p, "Layanan jarak jauh dijeda")
        hit(p, "Hubungkan Supabase Otomatis")
        status(p, "Layanan jarak jauh dijeda")
        p.locator("#geminiKeyInput").fill("fixture-only")
        hit(p, "Simpan API Key")
        status(p, "tersimpan")
        p.locator("#sbUrlInput").fill(SUPABASE)
        p.locator("#sbKeyInput").fill(public_fixture_key())
        hit(p, "Simpan & Auto-Ping")
        status(p, "Auto-Ping dijeda")
        self.assertIsNone(p.evaluate("localStorage.getItem('bakery_device_id')"))

        navigator(p, "products")
        hit(p, "+ Tambah Produk")
        p.locator("#prodName").fill("Produk sintetis")
        hit(p, "Bantu Tulis AI")
        status(p, "Layanan jarak jauh dijeda")
        hit(p, "Template Instan")
        expect(p.locator("#prodDesc")).not_to_have_value("")
        p.locator("#modalProduct .close-x").click()
        navigator(p, "proposals")
        hit(p, "+ Buat Proposal Baru")
        hit(p, "Susun Bab dengan AI")
        status(p, "Layanan jarak jauh dijeda")
        p.locator("#modalProposal .close-x").click()
        navigator(p, "catalogs")
        hit(p.locator("#catalogList"), "Publikasikan Link")
        status(p, "Layanan jarak jauh dijeda")
        hit(p.locator("#catalogList"), "Preview")
        expect(p.locator("#modalCatalogPreview").get_by_role("link", name="Konsultasi Admin")).to_have_attribute(
            "href", re.compile(r"^https://wa\.me/")
        )
        self.assertEqual(requests, [])

    def test_rejects_production_or_mismatched_config(self):
        for changes in (
            {"mode": "production"},
            {"appOrigin": "https://app.staging.example.invalid"},
            {"workerOrigin": "https://apibakestudio.amndigitalsolution.my.id"},
            {"catalogOrigin": "https://katalog.amndigitalsolution.my.id"},
            {"geminiOrigin": "https://generativelanguage.googleapis.com"},
            {"workerOrigin": WORKER + "/other"},
            {"supabaseProjectOrigin": "https://not-a-project.example.invalid"},
        ):
            with self.subTest(changes=changes):
                context = self.context(config=stage_config(self.site, **changes), service_workers="block")
                page = self.page(context)
                navigator(page, "settings")
                expect(page.locator("#onlineStatus")).to_contain_text("Layanan jarak jauh dijeda")

    def test_staging_rejects_fetch_redirect_and_catalog_outside_config(self):
        requests = []
        mode = {"redirect": True}

        def observe(route):
            path = route.request.url
            requests.append(path)
            if path != WORKER + "/catalog/publish":
                route.abort()
            elif mode["redirect"]:
                route.fulfill(status=307, headers={
                    "location": "https://unexpected.example.invalid/api",
                    "access-control-allow-origin": self.site,
                })
            else:
                slug = route.request.post_data_json["slug"]
                route.fulfill(json={"slug": slug, "url": "https://outside-staging.example.invalid/" + slug})

        ctx = self.context(external=observe, config=stage_config(self.site), service_workers="block")
        p = self.page(ctx)
        navigator(p, "catalogs")
        hit(p.locator("#catalogList"), "Publikasikan Link")
        status(p, "Gagal terhubung ke server katalog")
        mode["redirect"] = False
        hit(p.locator("#catalogList"), "Publikasikan Link")
        status(p, "tidak mengembalikan link katalog yang valid")
        self.assertEqual(requests, [WORKER + "/catalog/publish"] * 2)
        expect(p.locator("#catalogList").get_by_role("link")).to_have_count(0)

    def test_responsive_layout_and_offline_cache(self):
        ctx = self.context(viewport={"width": 1280, "height": 850})
        p = self.page(ctx)
        sw_ready(p)
        p.evaluate("caches.open('studio02-other-app')")
        clickables = (
            ("products", "+ Tambah Produk", "modalProduct"),
            ("catalogs", "+ Buat Katalog Baru", "modalCatalog"),
            ("proposals", "+ Buat Proposal Baru", "modalProposal"),
        )
        for width in (320, 360, 390, 430, 768, 1280):
            p.set_viewport_size({"width": width, "height": 850})
            for tab in ("home", "brand", "products", "catalogs", "proposals", "settings", "guide"):
                navigator(p, tab)
                self.assertTrue(p.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), (width, tab))
            for tab, button, modal in clickables:
                navigator(p, tab)
                hit(p, button)
                box = p.locator(f"#{modal} .modal-box")
                self.assertTrue(box.evaluate("el => el.scrollWidth <= el.clientWidth + 1"), (width, modal))
                p.locator(f"#{modal} .close-x").click()
            navigator(p, "catalogs")
            hit(p.locator("#catalogList"), "Preview")
            self.assertTrue(p.locator("#modalCatalogPreview .modal-box").evaluate(
                "el => el.scrollWidth <= el.clientWidth + 1"
            ))
            p.locator("#modalCatalogPreview .close-x").click()
        manifest = p.request.get(self.site + "/manifest.json").json()
        self.assertEqual((manifest["display"], manifest["scope"]), ("standalone", "./"))
        ctx.set_offline(True)
        for path in ("/?utm_source=fixture", "/index.html?fixture=1"):
            self.assertTrue(p.goto(self.site + path).ok)
            expect(p.locator("#tab-home")).to_be_visible()
        self.assertTrue(p.evaluate("fetch('/missing.png').then(() => false, () => true)"))
        self.assertTrue(p.evaluate("caches.keys().then(keys => keys.includes('studio02-other-app'))"))

    def test_two_tabs_and_restore_snapshot(self):
        context = self.context(accept_downloads=True)
        first = self.page(context)
        second = self.page(context)
        navigator(first, "brand")
        first.locator("#brandName").fill("Perubahan tab pertama")
        hit(first, "Simpan Profil Brand")
        status(first, "berhasil disimpan")

        navigator(second, "brand")
        second.locator("#brandName").fill("Tab kedua tertinggal")
        hit(second, "Simpan Profil Brand")
        status(second, "Data sudah berubah di tab lain")
        expect(second.locator("#brandName")).to_have_value("Perubahan tab pertama")

        navigator(second, "settings")
        source = snapshot(second)
        import_fixture(second, source)
        restore = second.locator("#modalRestore")
        download_backup(second, restore, "Unduh Cadangan Sebelum Pulihkan")

        # Emulate the stale renderer-local read observed during the release regression.
        second.evaluate("""(key) => {
            const get = Storage.prototype.getItem;
            const old = localStorage.getItem(key);
            Storage.prototype.getItem = function(name) {
                return name === key ? old : get.call(this, name);
            };
            window.restoreStudioStorageGetter = () => { Storage.prototype.getItem = get; };
        }""", KEY)
        first.locator("#brandName").fill("Perubahan setelah cadangan")
        hit(first, "Simpan Profil Brand")
        status(first, "berhasil disimpan")
        hit(restore, "Pulihkan Data")
        status(second, re.compile("Data (sudah )?berubah"))
        second.evaluate("window.restoreStudioStorageGetter()")
        self.assertEqual(snapshot(first)["brand"]["name"], "Perubahan setelah cadangan")
        second.reload()
        self.assertEqual(snapshot(second)["brand"]["name"], "Perubahan setelah cadangan")
        if restore.is_visible():
            expect(second.locator("#confirmRestore")).to_be_disabled()

    def test_photo_formats_capacity_and_denied_storage(self):
        ctx = self.context()
        p = self.page(ctx)
        navigator(p, "products")
        for format, extension in (("JPEG", "jpg"), ("PNG", "png"), ("WEBP", "webp")):
            photo = io.BytesIO()
            Image.effect_noise((1000, 850), 85).convert("RGB").save(photo, format=format)
            hit(p, "+ Tambah Produk")
            p.locator("#prodName").fill("Foto sintetis " + format)
            p.locator("#prodPrice").fill("15000")
            p.locator("#prodImgFile").set_input_files({
                "name": "fixture." + extension, "mimeType": "image/" + format.lower(), "buffer": photo.getvalue()
            })
            expect(p.locator("#imgCompressInfo")).to_contain_text("Dikompres WebP")
            self.assertTrue(p.locator("#prodImgPreview").evaluate(
                "img => img.src.startsWith('data:image/webp;') && img.naturalWidth === 800"
            ))
            hit(p.locator("#modalProduct"), "Simpan Produk")
            status(p, "berhasil disimpan")

        capability = p.evaluate("""async () => {
            if (!('ImageDecoder' in window)) return null;
            return ImageDecoder.isTypeSupported('image/heic');
        }""")
        print(f"  Chromium ImageDecoder image/heic: {capability}", flush=True)
        hit(p, "+ Tambah Produk")
        p.locator("#prodImgFile").set_input_files({
            "name": "format-tidak-dikenal.bin", "mimeType": "application/octet-stream",
            "buffer": b"data uji sintetis yang bukan gambar",
        })
        status(p, "Format foto tidak bisa dibuka")
        p.locator("#modalProduct .close-x").click()

        persisted = snapshot(p)
        img = persisted["products"][0]["image"]
        # Build a realistic collection from an image produced by the real editor.
        # Repeated reassignment uses actual browser quota, including the write that fails.
        outcome = p.evaluate("""([key, persisted, img]) => {
            let last = 0;
            for (let count = 1; count <= 80; count++) {
              const products = Array.from({length: count}, (_, i) => ({
                id: 'foto-' + i, name: 'Kue ' + i, category: persisted.categories[0],
                price: 15000, desc: 'Foto produk sintetis', image: img
              }));
              try {
                localStorage.setItem(key, JSON.stringify({...persisted, products}));
                last = count;
              } catch (error) {
                return {last, error: error.name};
              }
            }
            return {last};
        }""", [KEY, persisted, img])
        self.assertEqual(outcome.get("error"), "QuotaExceededError")
        self.assertGreaterEqual(outcome["last"], 10)
        self.assertLessEqual(outcome["last"], 80)
        last_good = snapshot(p)
        self.assertEqual(len(last_good["products"]), outcome["last"])
        print(f"  Chromium localStorage: {outcome['last']} foto 800×800, {round(len(img)*0.75/1024)} KiB WebP per foto", flush=True)
        p.reload()
        navigator(p, "settings")
        expect(p.locator("#storageWarning")).to_be_visible()

        p.evaluate("""(key) => {
            const set = Storage.prototype.setItem;
            Storage.prototype.setItem = function(name, value) {
              if (name === key) throw new DOMException('synthetic quota', 'QuotaExceededError');
              return set.call(this, name, value);
            };
        }""", KEY)
        navigator(p, "brand")
        p.locator("#brandName").fill("Simpan ditolak kuota")
        hit(p, "Simpan Profil Brand")
        status(p, "Penyimpanan browser penuh")
        self.assertEqual(snapshot(p), last_good)
        p.reload()
        p.evaluate("""(key) => {
            const set = Storage.prototype.setItem;
            Storage.prototype.setItem = function(name, value) {
              if (name === key) throw new DOMException('synthetic access denied', 'SecurityError');
              return set.call(this, name, value);
            };
        }""", KEY)
        navigator(p, "brand")
        p.locator("#brandName").fill("Simpan ditolak izin")
        hit(p, "Simpan Profil Brand")
        status(p, "Browser menolak penyimpanan")
        self.assertEqual(snapshot(p), last_good)


if __name__ == "__main__":
    unittest.main(verbosity=2)
