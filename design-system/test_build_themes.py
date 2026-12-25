"""Unit tests for Hassle Workshop resource-pack design system builder and title lint rule."""

from __future__ import annotations

import re
import sys
import tempfile
import unittest
from pathlib import Path

DS_ROOT = Path(__file__).resolve().parent
REPO_ROOT = DS_ROOT.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
for p in (DS_ROOT, SCRIPTS_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import build_themes  # noqa: E402
import lint_theme_css  # noqa: E402


class TestDesignSystem(unittest.TestCase):
    def test_all_token_manifests_share_required_keys(self) -> None:
        packs = build_themes.discover_token_packs()
        self.assertGreaterEqual(len(packs), 4)
        for name in ("workshop-style", "bmw-m", "heartbreak", "yellow-black"):
            self.assertIn(name, packs)
            tok = build_themes.load_tokens(name)
            self.assertEqual(tok["name"], name)
            self.assertIn(tok["eol"], ("LF", "CRLF"))

    def test_render_template_conditionals_and_strict_keys(self) -> None:
        tok = {
            "text_primary": "#FFFFFF",
            "flags": {"show_a": True, "show_b": False},
        }
        tpl = (
            "a { color: {{text_primary}}; }\n"
            "{{#if show_a}}b { color: #000; }\n{{/if}}"
            "{{#if show_b}}c { color: #f00; }\n{{/if}}"
        )
        out = build_themes.render_template(tpl, tok)
        self.assertIn("color: #FFFFFF;", out)
        self.assertIn("b { color: #000; }", out)
        self.assertNotIn("c { color: #f00; }", out)
        self.assertNotIn("{{", out)

        with self.assertRaises(KeyError):
            build_themes.render_template("x { color: {{missing_key}}; }", tok)

        with self.assertRaises(KeyError):
            build_themes.render_template("{{#if missing_flag}}x{}{{/if}}", tok)

    def test_build_pack_css_eol_and_no_unresolved_placeholders(self) -> None:
        for name, expected_eol in (
            ("workshop-style", "CRLF"),
            ("bmw-m", "LF"),
            ("heartbreak", "LF"),
            ("yellow-black", "LF"),
        ):
            raw, _out_path = build_themes.build_pack_css(name)
            self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), f"{name} has BOM")
            crlf = raw.count(b"\r\n")
            lf_only = raw.replace(b"\r\n", b"").count(b"\n")
            if expected_eol == "CRLF":
                self.assertGreater(crlf, 0)
                self.assertEqual(lf_only, 0)
            else:
                self.assertEqual(crlf, 0)
                self.assertGreater(lf_only, 0)
            txt = raw.decode("utf-8")
            self.assertNotIn("{{", txt)
            self.assertNotIn("}}", txt)
            self.assertNotIn("@import", txt)
            self.assertNotIn("--ws-", txt)
            self.assertNotIn("--hws-", txt)

    def test_lint_catches_filled_title_banner_and_allows_transparent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.css"
            bad.write_text(
                "body .dialog-surface.dialog.window .dialog-title__text {\n"
                "  color: #FFF0F7 !important;\n"
                "  background: linear-gradient(90deg, #FF2E88 0%, #EC4899 100%) !important;\n"
                "}\n",
                encoding="utf-8",
            )
            issues_bad = lint_theme_css.lint_pack("heartbreak", bad, "LF")
            codes_bad = [i.code for i in issues_bad]
            self.assertIn("filled-title-banner", codes_bad)

            good = Path(tmp) / "good.css"
            good.write_text(
                "body .dialog-surface.dialog.window .dialog-title__text {\n"
                "  color: #FFF0F7 !important;\n"
                "  background: transparent !important;\n"
                "  border-left: 3px solid #FF3B94 !important;\n"
                "}\n",
                encoding="utf-8",
            )
            issues_good = lint_theme_css.lint_pack("heartbreak", good, "LF")
            codes_good = [i.code for i in issues_good]
            self.assertNotIn("filled-title-banner", codes_good)

    def test_wave2_layers_and_fixes_present(self) -> None:
        layers = sorted(p.name for p in build_themes.LAYERS_DIR.glob("*.css.tmpl"))
        self.assertEqual(
            layers,
            [
                "01-system-core.css.tmpl",
                "02-trade-and-market.css.tmpl",
                "03-world-and-player.css.tmpl",
            ],
        )
        for lf in build_themes.LAYERS_DIR.glob("*.css.tmpl"):
            body = lf.read_text(encoding="utf-8")
            # Never wipe item icons with background-image: none on inventory slots
            for chunk in body.split("}"):
                if ".inventory-container__slot" in chunk:
                    self.assertNotIn("background-image: none", chunk)
                    self.assertNotIn("background:", chunk)

        for name in ("workshop-style", "bmw-m", "heartbreak", "yellow-black"):
            raw, _out = build_themes.build_pack_css(name)
            txt = raw.decode("utf-8")
            self.assertIn(".auction-lot-timer__colon", txt)
            self.assertIn(".stall__good-data .data .name", txt)
            self.assertIn(".trade-items-input_unfocused input", txt)
            self.assertIn(".pause-menu .dialog-surface", txt)
            self.assertIn(".select-spawn__item:nth-child(2n)", txt)
            self.assertIn("img.controls-button-icon_esc-hover", txt)
            if name in ("bmw-m", "heartbreak", "yellow-black"):
                self.assertIn(".cars-shop__result-button.cancel", txt)
            else:
                self.assertNotIn("/* 1. CarsShop: unobstructed 3D viewport", txt)
            if name == "heartbreak":
                self.assertIn("#C71A6B", txt)
                self.assertNotIn("#D61F74", txt)

    def test_lint_catches_controls_img_opacity_leak(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.css"
            bad.write_text(
                "body .universal-store .controls-button-content img {\n"
                "  filter: brightness(0) invert(1) !important;\n"
                "  opacity: 0.96 !important;\n"
                "}\n",
                encoding="utf-8",
            )
            codes_bad = [i.code for i in lint_theme_css.lint_pack("bmw-m", bad, "LF")]
            self.assertIn("controls-img-opacity", codes_bad)

            good = Path(tmp) / "good.css"
            good.write_text(
                "body .universal-store .controls-button-content img {\n"
                "  filter: brightness(0) invert(1) !important;\n"
                "}\n"
                "body .controls-button .controls-button-content img.controls-button-icon_esc-hover {\n"
                "  opacity: 0 !important;\n"
                "}\n",
                encoding="utf-8",
            )
            codes_good = [i.code for i in lint_theme_css.lint_pack("bmw-m", good, "LF")]
            self.assertNotIn("controls-img-opacity", codes_good)

    def test_deploy_pack_to_dev_uses_config_id_and_copies_assets(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dev_root = Path(tmp) / "dev-resource-packs"
            dst = build_themes.deploy_pack_to_dev("workshop-style", dev_root)
            self.assertEqual(dst.name, "sokolovds.workshop-style")
            self.assertTrue((dst / "config.json").is_file())
            self.assertTrue((dst / "assets" / "theme.css").is_file())
            src_css = build_themes.REPO_ROOT / "workshop-style" / "assets" / "theme.css"
            self.assertEqual((dst / "assets" / "theme.css").read_bytes(), src_css.read_bytes())

    def test_entry_group_hero_layouts_distinct_and_lf(self) -> None:
        markers = {
            "bmw-m": "BMW M PERFORMANCE | IDRIVE",
            "heartbreak": "HEARTBREAK | EDITION",
            "workshop-style": "HASSLE WORKSHOP | ACCESS TERMINAL",
            "yellow-black": "YELLOW BLACK",
        }
        for name, marker in markers.items():
            hero_path = build_themes.OVERRIDES_DIR / name / "hero.css"
            self.assertTrue(hero_path.is_file(), f"Missing hero.css for {name}")
            raw_hero = hero_path.read_bytes()
            self.assertFalse(raw_hero.startswith(b"\xef\xbb\xbf"), f"{name}/hero.css has BOM")
            self.assertEqual(raw_hero.count(b"\r\n"), 0, f"{name}/hero.css must use LF")
            hero_txt = raw_hero.decode("utf-8")
            self.assertIn(marker, hero_txt)
            raw_out, _out_path = build_themes.build_pack_css(name)
            out_txt = raw_out.decode("utf-8")
            self.assertIn(marker, out_txt)
            for other_name, other_marker in markers.items():
                if other_name != name:
                    self.assertNotIn(other_marker, out_txt)

    def test_market_group_hero_layouts_distinct(self) -> None:
        expectations = {
            "bmw-m": [
                "flex-direction: row !important;",
                "flex-direction: row-reverse !important;",
                "width: 26vh !important;",
                "flex: 0 0 12.9vh !important;",
                "flex: 1 1 0 !important;",
                "width: auto !important;",
            ],
            "heartbreak": [
                "body .trade .trade__cards {\n  flex-direction: column !important;",
                "body .auction .auction-panel {\n  flex-direction: column !important;",
                "body .st-card .st-card__container {",
            ],
            "workshop-style": [
                "HASSLE WORKSHOP | NOTARY EXCHANGE",
                "body .auction .auction-panel {\n  flex-direction: row-reverse !important;",
                "margin-top: 3.4vh !important;",
                "flex: 1 1 0 !important;",
                "width: auto !important;",
            ],
            "yellow-black": [
                "YELLOW BLACK | EXCHANGE",
                "body .pause-menu .pause-menu__main {\n  display: flex !important;\n  flex-direction: row !important;",
                "body .auction .auction-panel {\n  flex-direction: column !important;",
                "flex: 1 1 0 !important;",
                "width: auto !important;",
            ],
        }
        for name, snippets in expectations.items():
            hero_path = build_themes.OVERRIDES_DIR / name / "hero.css"
            raw = hero_path.read_bytes()
            self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), f"{name}/hero.css has BOM")
            self.assertEqual(raw.count(b"\r\n"), 0, f"{name}/hero.css must use LF")
            txt = raw.decode("utf-8")
            self.assertNotIn("//", txt, f"{name}/hero.css must not contain '//'")
            for sn in snippets:
                self.assertIn(sn, txt, f"{name}/hero.css missing expected snippet: {sn!r}")

    def test_select_spawn_preserves_two_column_wasd_grid(self) -> None:
        for name in ("bmw-m", "heartbreak", "workshop-style", "yellow-black"):
            hero_path = build_themes.OVERRIDES_DIR / name / "hero.css"
            txt = hero_path.read_text(encoding="utf-8")
            self.assertIn("flex: 0 0 48.6% !important;", txt, f"{name}/hero.css must lock 2-col 48.6% cards")
            self.assertIn(
                "body .select-spawn .select-spawn__item:nth-child(2n) {\n  margin-right: 0 !important;\n}",
                txt,
                f"{name}/hero.css must clear right margin on even SelectSpawn cards",
            )
            self.assertNotIn(
                "body .select-spawn .select-spawn__group {\n  display: flex !important;\n  flex-direction: column !important;",
                txt,
                f"{name}/hero.css must not collapse SelectSpawn group to 1 column",
            )

    def test_variable_content_windows_preserve_fixed_heights(self) -> None:
        expected_container_heights = {
            "bmw-m": "64vh",
            "heartbreak": "68vh",
            "workshop-style": "65vh",
            "yellow-black": "66vh",
        }
        for name, auc_h in expected_container_heights.items():
            css_bytes, _out_path = build_themes.build_pack_css(name)
            css = css_bytes.decode("utf-8").replace("\r\n", "\n")
            self.assertNotIn(
                "body .auction .auction-lots {\n  flex-direction: column !important;\n  flex-wrap: nowrap !important;\n  height: auto !important;",
                css,
                f"{name} must not let .auction-lots collapse with height: auto",
            )
            self.assertIn(f"height: {auc_h} !important;\n  min-height: {auc_h} !important;", css)
            self.assertIn("min-height: 44.5vh !important;", css)
            self.assertIn("height: 70vh !important;\n  min-height: 70vh !important;\n  max-height: 70vh !important;", css)
            self.assertIn("min-height: 24.5vw !important;", css)

    def test_lint_catches_display_contents_auto_height_and_corner_bleed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.css"
            bad.write_text(
                "body .foo { display: contents !important; }\n"
                "body .auction .auction-lots { height: auto !important; }\n"
                "body .trade {\n"
                "  border-radius: 14px !important;\n"
                "  border-top: 3px solid #1C69D4 !important;\n"
                "}\n",
                encoding="utf-8",
            )
            issues_bad = lint_theme_css.lint_pack("bmw-m", bad, "LF")
            by_code = {i.code: i.severity for i in issues_bad}
            self.assertEqual(by_code.get("gameface-display:contents"), "ERROR")
            self.assertEqual(by_code.get("auto-height-list"), "WARN")
            self.assertEqual(by_code.get("corner-bleed-risk"), "WARN")

            good = Path(tmp) / "good.css"
            good.write_text(
                "body .auction .auction-lots { height: 46vh !important; }\n"
                "body .trade {\n"
                "  border-radius: 14px !important;\n"
                "  border-top: 3px solid #1C69D4 !important;\n"
                "  background-clip: padding-box !important;\n"
                "}\n",
                encoding="utf-8",
            )
            codes_good = [i.code for i in lint_theme_css.lint_pack("bmw-m", good, "LF")]
            self.assertNotIn("gameface-display:contents", codes_good)
            self.assertNotIn("auto-height-list", codes_good)
            self.assertNotIn("corner-bleed-risk", codes_good)

    def test_minimap_footer_never_covers_full_map(self) -> None:
        rule_re = re.compile(r"([^{}]+)\{([^{}]*)\}")
        footer_sel_re = re.compile(r"\.hud-hassle-map__footer(?![a-zA-Z0-9_-])")
        for name in ("workshop-style", "heartbreak", "bmw-m", "yellow-black"):
            tok = build_themes.load_tokens(name)
            self.assertNotIn("hud_footer_bg", tok["flags"], f"{name} must not keep obsolete hud_footer_bg flag")
            raw, _out_path = build_themes.build_pack_css(name)
            css = re.sub(r"/\*.*?\*/", "", raw.decode("utf-8"), flags=re.DOTALL)
            footer_rules = [
                body
                for sel, body in rule_re.findall(css)
                if footer_sel_re.search(sel)
            ]
            self.assertGreaterEqual(len(footer_rules), 1, f"{name} must style .hud-hassle-map__footer")
            for body in footer_rules:
                self.assertIn("top: auto !important;", body, f"{name} footer must not stretch from top: 0")
                self.assertIn("linear-gradient(", body, f"{name} footer must use a gradient fade, not solid fill")


if __name__ == "__main__":
    unittest.main()
