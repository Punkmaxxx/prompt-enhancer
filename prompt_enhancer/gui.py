"""
Flet GUI — A beautiful desktop application for Prompt Enhancer.

Run with:
    python -m prompt_enhancer.gui
    # or after package install:
    prompt-enhancer-gui
"""

import asyncio
import logging
from copy import deepcopy
from typing import Optional

try:
    import flet as ft
except ImportError:
    import sys
    print("❌ Flet is required for the GUI. Install it with:")
    print("   pip install 'prompt-enhancer[gui]'")
    sys.exit(1)

from . import enhancer, templates

logger = logging.getLogger(__name__)

# ── Theme colours ────────────────────────────────────────────────────

THEME = {
    "bg": "#0d1117",
    "surface": "#161b22",
    "surface_hover": "#1c2333",
    "border": "#30363d",
    "text": "#e6edf3",
    "text_muted": "#8b949e",
    "accent": "#58a6ff",
    "accent_hover": "#79c0ff",
    "green": "#3fb950",
    "orange": "#d29922",
    "red": "#f85149",
    "success_bg": "rgba(63,185,80,0.1)",
    "domain_colors": {
        "business": "#d29922",
        "career": "#58a6ff",
        "writing": "#f0883e",
        "meetings": "#bc8cff",
        "coding": "#3fb950",
        "summary": "#79c0ff",
        "research": "#f778ba",
        "education": "#56d4dd",
        "lifestyle": "#ffa198",
        "creative": "#d2a8ff",
        "general": "#8b949e",
    },
}


def domain_color(domain: str) -> str:
    return THEME["domain_colors"].get(domain, THEME["text_muted"])


# ── Application ──────────────────────────────────────────────────────

class PromptEnhancerApp:
    """Main Flet application."""

    def __init__(self):
        self.page: Optional[ft.Page] = None

        # State
        self.result: Optional[enhancer.EnhancementResult] = None
        self.llm_config = enhancer.LLMConfig()

        # Controls (populated in build())
        self.input_field: Optional[ft.TextField] = None
        self.output_field: Optional[ft.Markdown] = None
        self.enhance_btn: Optional[ft.FilledTonalButton] = None
        self.method_toggle: Optional[ft.Switch] = None
        self.domain_dropdown: Optional[ft.Dropdown] = None
        self.selected_domain: Optional[str] = None
        self.domain_badge: Optional[ft.Container] = None
        self.method_badge: Optional[ft.Container] = None
        self.copy_btn: Optional[ft.IconButton] = None
        self.result_card: Optional[ft.Container] = None
        self.status_bar: Optional[ft.Container] = None
        self.settings_dialog: Optional[ft.AlertDialog] = None
        self.url_field: Optional[ft.TextField] = None
        self.model_field: Optional[ft.TextField] = None
        self.temp_slider: Optional[ft.Slider] = None

    # ── Theme management ───────────────────────────────────────────

    def build_theme(self) -> ft.Theme:
        """Build a custom dark theme."""
        return ft.Theme(
            color_scheme_seed=THEME["accent"],
            color_scheme=ft.ColorScheme(
                primary=ft.Colors.BLUE_400,
                on_primary=ft.Colors.WHITE,
                primary_container=ft.Colors.BLUE_900,
                secondary=ft.Colors.GREY_400,
                surface=THEME["surface"],
                on_surface=THEME["text"],
                surface_container_highest=THEME["surface"],
                outline=THEME["border"],
                outline_variant=THEME["border"],
            ),
            use_material3=True,
        )

    # ── Build UI ───────────────────────────────────────────────────

    def build(self, page: ft.Page) -> None:
        """Build the full UI."""
        self.page = page
        page.title = "Prompt Enhancer"
        page.theme = self.build_theme()
        page.theme_mode = ft.ThemeMode.DARK
        page.bgcolor = THEME["bg"]
        page.padding = 0
        page.window.width = 1100
        page.window.height = 760
        page.window.min_width = 800
        page.window.min_height = 600

        # Settings dialog
        self._build_settings_dialog()

        # Top app bar
        appbar = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text("🤠", size=28),
                            ft.Text("Prompt", size=22, weight=ft.FontWeight.W_700,
                                    color=THEME["text"]),
                            ft.Text("Enhancer", size=22, weight=ft.FontWeight.W_700,
                                    color=THEME["accent"]),
                        ],
                        spacing=8,
                    ),
                    ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.INFO_OUTLINE, size=18, color=THEME["text_muted"]),
                                    ft.Text("v1.0.0", size=12, color=THEME["text_muted"]),
                                ], spacing=4),
                                padding=ft.Padding.symmetric(horizontal=12, vertical=4),
                                border=ft.Border.all(1, THEME["border"]),
                                border_radius=20,
                            ),
                            ft.IconButton(
                                icon=ft.Icons.SETTINGS_OUTLINED,
                                icon_size=22,
                                icon_color=THEME["text_muted"],
                                on_click=lambda _: self._open_settings(),
                                tooltip="Settings",
                            ),
                        ],
                        spacing=8,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            padding=ft.Padding.symmetric(horizontal=24, vertical=12),
            bgcolor=THEME["surface"],
            border=ft.Border.only(bottom=ft.BorderSide(1, THEME["border"])),
        )

        # ── Input panel ────────────────────────────────────────────

        self.input_field = ft.TextField(
            hint_text="Enter your lazy prompt here...",
            hint_style=ft.TextStyle(color=THEME["text_muted"], italic=True),
            multiline=True,
            min_lines=6,
            max_lines=12,
            text_size=14,
            color=THEME["text"],
            cursor_color=THEME["accent"],
            border={
                ft.ControlState.DEFAULT: ft.OutlineInputBorder(
                    border_radius=12,
                    side=ft.BorderSide(1.5, THEME["border"]),
                ),
                ft.ControlState.FOCUSED: ft.OutlineInputBorder(
                    border_radius=12,
                    side=ft.BorderSide(1.5, THEME["accent"]),
                ),
            },
            focused_bgcolor=THEME["surface"],
            bgcolor=THEME["surface"],
            fill_color=THEME["surface"],
            content_padding=ft.Padding.all(16),
            text_style=ft.TextStyle(font_family="monospace"),
            shift_enter=True,
            on_submit=lambda _: self._do_enhance(),
        )

        # Domain / category dropdown
        domain_options = [
            ("auto", "Auto-detect"),
            ("business", "Business"),
            ("career", "Career"),
            ("writing", "Writing & Emails"),
            ("meetings", "Meetings & Planning"),
            ("coding", "Coding & Technical"),
            ("summary", "Summary"),
            ("research", "Research & Analysis"),
            ("education", "Education"),
            ("lifestyle", "Lifestyle"),
            ("creative", "Creative"),
        ]

        self.domain_dropdown = ft.Dropdown(
            value="auto",
            label="Prompt Category",
            hint_text="Select a category or leave as Auto-detect",
            options=[
                ft.DropdownOption(key=k, text=v)
                for k, v in domain_options
            ],
            on_select=lambda e: self._on_domain_change(),
            bgcolor=THEME["surface"],
            color=THEME["text"],
            border=ft.OutlineInputBorder(
                border_radius=10,
                side=ft.BorderSide(1, THEME["border"]),
            ),
            text_size=13,
            content_padding=ft.Padding.symmetric(horizontal=12, vertical=8),
        )

        # Method toggle
        self.method_toggle = ft.Switch(
            value=True,
            active_color=THEME["green"],
            active_track_color="rgba(63,185,80,0.2)",
            inactive_track_color=THEME["border"],
            thumb_color={ft.ControlState.SELECTED: THEME["green"]},
            on_change=self._on_method_change,
        )

        method_label = ft.Column(
            controls=[
                ft.Text("LLM Enhancement", size=13, weight=ft.FontWeight.W_600, color=THEME["text"]),
                ft.Text("Uses LM Studio, falls back to template", size=10, color=THEME["text_muted"]),
            ],
            spacing=1,
        )

        # Enhance button
        self.enhance_btn = ft.FilledTonalButton(
            content=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.AUTO_AWESOME, size=20, color=ft.Colors.WHITE),
                    ft.Text("Enhance", size=15, weight=ft.FontWeight.W_600, color=ft.Colors.WHITE),
                ],
                spacing=8,
            ),
            style=ft.ButtonStyle(
                bgcolor=THEME["accent"],
                shape=ft.RoundedRectangleBorder(radius=12),
                padding=ft.Padding.symmetric(horizontal=24, vertical=14),
                elevation={"pressed": 0, "": 2},
                shadow_color=THEME["accent"] + ",0.3",
            ),
            on_click=lambda _: self._do_enhance(),
        )

        clear_btn = ft.TextButton(
            content=ft.Text("Clear", size=13, color=THEME["text_muted"]),
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=10),
                padding=ft.Padding.symmetric(horizontal=16, vertical=10),
            ),
            on_click=lambda _: self._clear(),
        )

        input_panel = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text("Your Prompt", size=13, weight=ft.FontWeight.W_600,
                            color=THEME["text_muted"]),
                    ft.Container(height=4),
                    self.input_field,
                    ft.Container(height=8),
                    self.domain_dropdown,
                    ft.Container(height=4),
                    ft.Row(
                        controls=[clear_btn, self.enhance_btn],
                        spacing=8,
                        alignment=ft.MainAxisAlignment.END,
                    ),
                    ft.Container(height=2),
                    ft.Row(
                        controls=[
                            self.method_toggle,
                            method_label,
                        ],
                        spacing=6,
                        alignment=ft.MainAxisAlignment.START,
                    ),
                ],
                spacing=0,
                scroll=ft.ScrollMode.AUTO,
            ),
            padding=ft.Padding.symmetric(horizontal=24, vertical=16),
            expand=True,
        )

        # ── Result panel ──────────────────────────────────────────

        # Domain + method badges
        self.domain_badge = ft.Container(
            content=ft.Row([
                ft.Icon(ft.Icons.LABEL_OUTLINE, size=14, color=THEME["text_muted"]),
                ft.Text("domain", size=12, weight=ft.FontWeight.W_500, color=THEME["text_muted"]),
            ], spacing=4),
            padding=ft.Padding.symmetric(horizontal=10, vertical=4),
            border_radius=16,
            bgcolor=THEME["surface"],
            border=ft.Border.all(1, THEME["border"]),
        )

        self.method_badge = ft.Container(
            content=ft.Row([
                ft.Icon(ft.Icons.MEMORY, size=14, color=THEME["green"]),
                ft.Text("LLM", size=12, weight=ft.FontWeight.W_500, color=THEME["green"]),
            ], spacing=4),
            padding=ft.Padding.symmetric(horizontal=10, vertical=4),
            border_radius=16,
            bgcolor=THEME["success_bg"],
            border=ft.Border.all(1, "rgba(63,185,80,0.2)"),
        )

        self.copy_btn = ft.IconButton(
            icon=ft.Icons.CONTENT_COPY_OUTLINED,
            icon_size=18,
            icon_color=THEME["text_muted"],
            on_click=lambda _: self._copy_result(),
            tooltip="Copy to clipboard",
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=8),
            ),
        )

        result_header = ft.Row(
            controls=[
                ft.Row(
                    controls=[self.domain_badge, self.method_badge],
                    spacing=8,
                ),
                self.copy_btn,
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )

        self.output_field = ft.Markdown(
            value="Your enhanced prompt will appear here",
            selectable=True,
            extension_set=ft.MarkdownExtensionSet.GITHUB_FLAVORED,
            code_theme="monokai-sublime",
            code_style_sheet={
                "fontFamily": "'SF Mono', 'Cascadia Code', 'Consolas', monospace",
                "fontSize": 13,
            },
            fit_content=True,
        )

        # Scrollable output container
        output_scroll = ft.Container(
            content=ft.Column(
                controls=[
                    self.output_field,
                ],
                scroll=ft.ScrollMode.AUTO,
                expand=True,
            ),
            padding=ft.Padding.all(20),
            bgcolor=THEME["surface"],
            border_radius=12,
            border=ft.Border.all(1, THEME["border"]),
            expand=True,
        )

        self.result_card = ft.Container(
            content=ft.Column(
                controls=[
                    result_header,
                    ft.Container(height=12),
                    output_scroll,
                ],
                spacing=0,
                expand=True,
            ),
            padding=ft.Padding.all(24),
            expand=True,
            visible=False,
            animate=ft.Animation(300, "ease"),
        )

        # Placeholder when no result
        self.placeholder = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Container(height=80),
                    ft.Icon(ft.Icons.AUTO_AWESOME, size=56, color=THEME["border"]),
                    ft.Container(height=16),
                    ft.Text("Your enhanced prompt will appear here",
                            size=16, color=THEME["text_muted"]),
                    ft.Text("Enter a prompt and click Enhance",
                            size=13, color=THEME["text_muted"]),
                    ft.Container(height=8),
                    ft.Text("Ctrl+Enter to enhance", size=11,
                            color=THEME["text_muted"] + ",0.4"),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            expand=True,
            visible=True,
            animate=ft.Animation(300, "ease"),
        )

        # Stack placeholder and result
        result_area = ft.Stack(
            controls=[self.placeholder, self.result_card],
            expand=True,
        )

        # ── Main layout ───────────────────────────────────────────

        # Two-pane layout for wider screens
        main_content = ft.Row(
            controls=[
                ft.Container(
                    content=input_panel,
                    width=380,
                    border=ft.Border.only(right=ft.BorderSide(1, THEME["border"])),
                ),
                result_area,
            ],
            spacing=0,
            expand=True,
        )

        # ── Status bar ────────────────────────────────────────────

        self.status_bar = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Icon(ft.Icons.CIRCLE, size=8, color=THEME["text_muted"]),
                                padding=0,
                            ),
                            ft.Text("Ready", size=12, color=THEME["text_muted"]),
                        ],
                        spacing=6,
                    ),
                    ft.Text("Enter a prompt and press Enhance or Ctrl+Enter",
                            size=11, color=THEME["text_muted"] + ",0.5"),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            padding=ft.Padding.symmetric(horizontal=24, vertical=8),
            bgcolor=THEME["surface"],
            border=ft.Border.only(top=ft.BorderSide(1, THEME["border"])),
        )

        # ── Assemble page ─────────────────────────────────────────

        page.add(
            ft.Column(
                controls=[
                    appbar,
                    main_content,
                    self.status_bar,
                ],
                spacing=0,
                expand=True,
            )
        )

        page.update()

        # Focus input field
        self.page.run_task(self.input_field.focus)

    # ── Settings dialog ─────────────────────────────────────────────

    def _build_settings_dialog(self) -> None:
        """Build the settings dialog for LLM configuration."""
        self.url_field = ft.TextField(
            label="LM Studio URL",
            value=self.llm_config.base_url,
            hint_text="http://127.0.0.1:1234/v1",
            text_size=13,
            border_radius=8,
            border_color=THEME["border"],
            focused_border_color=THEME["accent"],
            bgcolor=THEME["bg"],
            fill_color=THEME["bg"],
            color=THEME["text"],
        )
        self.model_field = ft.TextField(
            label="Model (optional)",
            value=self.llm_config.model or "",
            hint_text="e.g. lfm2.5-24b (leave empty for server default)",
            text_size=13,
            border_radius=8,
            border_color=THEME["border"],
            focused_border_color=THEME["accent"],
            bgcolor=THEME["bg"],
            fill_color=THEME["bg"],
            color=THEME["text"],
        )
        self.temp_slider = ft.Slider(
            label="Temperature: {value}",
            min=0.0,
            max=1.0,
            divisions=20,
            value=self.llm_config.temperature,
            active_color=THEME["accent"],
            inactive_color=THEME["border"],
        )

        self.settings_dialog = ft.AlertDialog(
            title=ft.Row([
                ft.Icon(ft.Icons.SETTINGS, size=24, color=THEME["accent"]),
                ft.Text("  Settings", size=18, weight=ft.FontWeight.W_600, color=THEME["text"]),
            ], spacing=4),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text("LLM Configuration", size=13, weight=ft.FontWeight.W_500,
                                color=THEME["text_muted"]),
                        ft.Container(height=8),
                        self.url_field,
                        ft.Container(height=8),
                        self.model_field,
                        ft.Container(height=12),
                        ft.Text(f"Temperature: {self.llm_config.temperature:.1f}",
                                size=12, color=THEME["text_muted"]),
                        self.temp_slider,
                        ft.Container(height=4),
                        ft.Container(
                            content=ft.Row([
                                ft.Icon(ft.Icons.INFO_OUTLINE, size=14, color=THEME["text_muted"]),
                                ft.Text("Changes apply immediately to the next enhancement",
                                        size=11, color=THEME["text_muted"]),
                            ], spacing=6),
                        ),
                    ],
                    spacing=0,
                    width=400,
                ),
                padding=ft.Padding.all(8),
            ),
            actions=[
                ft.TextButton(
                    content=ft.Text("Test Connection", size=13, color=THEME["accent"]),
                    on_click=lambda _: self._test_connection(),
                ),
                ft.FilledTonalButton(
                    content=ft.Text("Save", size=13, color=ft.Colors.WHITE),
                    style=ft.ButtonStyle(bgcolor=THEME["accent"]),
                    on_click=lambda _: self._save_settings(),
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
            bgcolor=THEME["surface"],
        )

    def _open_settings(self) -> None:
        """Open the settings dialog."""
        if self.settings_dialog:
            self.page.show_dialog(self.settings_dialog)

    def _save_settings(self) -> None:
        """Save settings from dialog."""
        self.llm_config.base_url = self.url_field.value.strip()
        self.llm_config.model = self.model_field.value.strip() or None
        self.llm_config.temperature = round(self.temp_slider.value, 1)
        self.settings_dialog.open = False
        self.page.update()
        self._set_status(f"Settings saved — LLM endpoint: {self.llm_config.base_url}")

    def _test_connection(self) -> None:
        """Test the LLM connection."""
        import requests

        url = self.url_field.value.strip()
        self._set_status("Testing connection...")
        try:
            r = requests.get(f"{url}/models", timeout=5)
            if r.status_code == 200:
                models = r.json().get("data", [])
                msg = f"✓ Connected! {len(models)} model(s) available"
                self._show_snack(msg, THEME["green"])
                self._set_status(msg)
            else:
                self._show_snack(f"Server returned status {r.status_code}", THEME["orange"])
        except requests.ConnectionError:
            self._show_snack(f"✗ Could not connect to {url}", THEME["red"])
        except Exception as e:
            self._show_snack(f"✗ Error: {e}", THEME["red"])

    # ── Actions ────────────────────────────────────────────────────

    def _on_domain_change(self) -> None:
        """Handle domain dropdown change."""
        val = self.domain_dropdown.value
        if val == "auto":
            self.selected_domain = None
            self._set_status("Domain: auto-detect")
        else:
            self.selected_domain = val
            self._set_status(f"Domain: {val}")

    def _on_method_change(self, e) -> None:
        """Handle method toggle change."""
        use_llm = self.method_toggle.value
        if use_llm:
            self.method_badge.content = ft.Row([
                ft.Icon(ft.Icons.MEMORY, size=14, color=THEME["green"]),
                ft.Text("LLM", size=12, weight=ft.FontWeight.W_500, color=THEME["green"]),
            ], spacing=4)
            self.method_badge.border = ft.Border.all(1, "rgba(63,185,80,0.2)")
            self.method_badge.bgcolor = THEME["success_bg"]
            self._set_status("LLM mode — will fall back to template if unavailable")
        else:
            self.method_badge.content = ft.Row([
                ft.Icon(ft.Icons.ARTICLE_OUTLINED, size=14, color=THEME["orange"]),
                ft.Text("Template", size=12, weight=ft.FontWeight.W_500, color=THEME["orange"]),
            ], spacing=4)
            self.method_badge.border = ft.Border.all(1, "rgba(210,153,34,0.2)")
            self.method_badge.bgcolor = "rgba(210,153,34,0.1)"
            self._set_status("Template mode — no LLM required")
        self.method_badge.update()

    def _do_enhance(self) -> None:
        """Enhance the current prompt."""
        prompt = self.input_field.value.strip()
        if not prompt:
            self._show_snack("Please enter a prompt first", THEME["orange"])
            return

        # Disable button during enhancement
        self.enhance_btn.disabled = True
        self.enhance_btn.content = ft.Row(
            controls=[
                ft.ProgressRing(width=18, height=18, stroke_width=2, color=ft.Colors.WHITE),
                ft.Text(" Enhancing...", size=15, weight=ft.FontWeight.W_600, color=ft.Colors.WHITE),
            ],
            spacing=8,
        )
        self.enhance_btn.update()
        self._set_status("Enhancing prompt...")

        try:
            result = enhancer.enhance(
                prompt,
                use_llm=self.method_toggle.value,
                llm_config=self.llm_config,
                domain=self.selected_domain,
            )
            self.result = result
            self._display_result(result)
            self._set_status(f"✓ Enhanced — {result.method.upper()} · {len(result.sections)} sections")

            # If using LLM and it fell back, show a subtle indicator
            if self.method_toggle.value and result.method == "template":
                self._show_snack("LLM unavailable — used template fallback", THEME["orange"])

        except Exception as ex:
            self._set_status(f"✗ Error: {ex}")
            self._show_snack(f"Enhancement failed: {ex}", THEME["red"])

        finally:
            self.enhance_btn.disabled = False
            self.enhance_btn.content = ft.Row(
                controls=[
                    ft.Icon(ft.Icons.AUTO_AWESOME, size=20, color=ft.Colors.WHITE),
                    ft.Text("Enhance", size=15, weight=ft.FontWeight.W_600, color=ft.Colors.WHITE),
                ],
                spacing=8,
            )
            self.enhance_btn.update()

    def _display_result(self, result: enhancer.EnhancementResult) -> None:
        """Display the enhancement result."""
        # Sync dropdown with auto-detected domain
        if self.selected_domain is None:
            self.domain_dropdown.value = result.domain
            self.domain_dropdown.update()

        # Update badges
        dom_color = domain_color(result.domain)
        self.domain_badge.content = ft.Row([
            ft.Icon(ft.Icons.LABEL_OUTLINE, size=14, color=dom_color),
            ft.Text(result.domain.capitalize(), size=12, weight=ft.FontWeight.W_500, color=dom_color),
        ], spacing=4)
        self.domain_badge.border = ft.Border.all(1, dom_color + ",0.3")

        method_color = THEME["green"] if result.method == "llm" else THEME["orange"]
        method_icon = ft.Icons.MEMORY if result.method == "llm" else ft.Icons.ARTICLE_OUTLINED
        method_label = "LLM" if result.method == "llm" else "Template"

        self.method_badge.content = ft.Row([
            ft.Icon(method_icon, size=14, color=method_color),
            ft.Text(method_label, size=12, weight=ft.FontWeight.W_500, color=method_color),
        ], spacing=4)

        # Update output
        self.output_field.value = result.enhanced_prompt

        # Show result card, hide placeholder
        self.placeholder.visible = False
        self.result_card.visible = True
        self.page.update()

    def _copy_result(self) -> None:
        """Copy the enhanced prompt to clipboard."""
        if self.result:
            async def _do_copy():
                cb = ft.Clipboard()
                await cb.set(self.result.enhanced_prompt)
            self.page.run_task(_do_copy)
            self._show_snack("✓ Copied to clipboard!", THEME["green"])
        else:
            self._show_snack("Nothing to copy", THEME["orange"])

    def _clear(self) -> None:
        """Clear the input and result."""
        self.input_field.value = ""
        self.result = None
        self.output_field.value = ""
        self.placeholder.visible = True
        self.result_card.visible = False
        self.page.run_task(self.input_field.focus)
        self._set_status("Cleared — ready for a new prompt")
        self.page.update()

    # ── UI helpers ─────────────────────────────────────────────────

    def _set_status(self, text: str) -> None:
        """Update the status bar text."""
        if self.status_bar:
            parts = text.split(" — ", 1)
            status_text = parts[0] if len(parts) <= 1 else parts[1]
            icon_color = THEME["green"] if text.startswith("✓") else \
                         THEME["red"] if text.startswith("✗") else THEME["text_muted"]
            self.status_bar.content = ft.Row(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Icon(ft.Icons.CIRCLE, size=8, color=icon_color),
                                padding=0,
                            ),
                            ft.Text(status_text, size=12, color=THEME["text_muted"]),
                        ],
                        spacing=6,
                    ),
                    ft.Text("Ctrl+Enter to enhance", size=11,
                            color=THEME["text_muted"] + ",0.5"),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            )
            self.status_bar.update()

    def _show_snack(self, message: str, color: str = THEME["text_muted"]) -> None:
        """Show a snackbar notification."""
        self.page.show_dialog(
            ft.SnackBar(
                content=ft.Text(message, size=13, color=THEME["text"]),
                bgcolor=color,
                duration=2500,
                behavior=ft.SnackBarBehavior.FLOATING,
                shape=ft.RoundedRectangleBorder(radius=10),
            )
        )


# ── Entry point ──────────────────────────────────────────────────────

def main():
    """Run the Flet GUI application."""
    app = PromptEnhancerApp()
    ft.run(main=app.build, view=ft.AppView.FLET_APP)


if __name__ == "__main__":
    main()