"""
DearPyGui desktop application for Prompt Enhancer.

Run with:
    python -m prompt_enhancer.dpg_gui
"""

import logging
import sys
from typing import Optional

import dearpygui.dearpygui as dpg

from . import enhancer, templates

logger = logging.getLogger(__name__)

# ── Colour palette ───────────────────────────────────────────────────

C_BG = (15, 17, 23)
C_SURFACE = (22, 27, 34)
C_SURFACE_HOVER = (28, 35, 51)
C_BORDER = (48, 54, 61)
C_TEXT = (230, 237, 243)
C_TEXT_MUTED = (139, 148, 158)
C_ACCENT = (88, 166, 255)
C_ACCENT_HOVER = (121, 192, 255)
C_GREEN = (63, 185, 80)
C_ORANGE = (210, 153, 34)
C_RED = (248, 81, 73)
C_DOMAIN_COLORS = {
    "business": (210, 153, 34),
    "career": (88, 166, 255),
    "writing": (240, 136, 62),
    "meetings": (188, 140, 255),
    "coding": (63, 185, 80),
    "summary": (121, 192, 255),
    "research": (247, 120, 186),
    "education": (86, 212, 221),
    "lifestyle": (255, 161, 152),
    "creative": (210, 168, 255),
    "product_design": (255, 193, 7),
    "legal": (174, 129, 255),
    "general": (139, 148, 158),
}

DOMAIN_OPTIONS = [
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


# ── Tags ─────────────────────────────────────────────────────────────

TAG_INPUT = "input_text"
TAG_DOMAIN = "domain_combo"
TAG_OUTPUT = "output_text"
TAG_STATUS = "status_text"
TAG_DOMAIN_BADGE = "domain_badge"
TAG_METHOD_BADGE = "method_badge"
TAG_ENHANCE_BTN = "enhance_btn"
TAG_METHOD_TOGGLE = "method_toggle"


# ── Theme Setup ──────────────────────────────────────────────────────

def setup_dark_theme():
    """Create and bind a dark theme matching the night-sky palette."""
    with dpg.theme() as global_theme:
        with dpg.theme_component(dpg.mvAll):
            # Window / background
            dpg.add_theme_color(dpg.mvThemeCol_WindowBg, C_SURFACE)
            dpg.add_theme_color(dpg.mvThemeCol_ChildBg, C_BG)
            dpg.add_theme_color(dpg.mvThemeCol_PopupBg, C_SURFACE)
            dpg.add_theme_color(dpg.mvThemeCol_Border, C_BORDER)
            dpg.add_theme_color(dpg.mvThemeCol_FrameBg, C_SURFACE)
            dpg.add_theme_color(dpg.mvThemeCol_FrameBgHovered, C_SURFACE_HOVER)
            dpg.add_theme_color(dpg.mvThemeCol_FrameBgActive, C_ACCENT)
            dpg.add_theme_color(dpg.mvThemeCol_TitleBg, C_BG)
            dpg.add_theme_color(dpg.mvThemeCol_TitleBgActive, C_SURFACE)
            dpg.add_theme_color(dpg.mvThemeCol_MenuBarBg, C_SURFACE)
            dpg.add_theme_color(dpg.mvThemeCol_Header, C_SURFACE_HOVER)
            dpg.add_theme_color(dpg.mvThemeCol_HeaderHovered, C_BORDER)
            dpg.add_theme_color(dpg.mvThemeCol_Button, C_ACCENT)
            dpg.add_theme_color(dpg.mvThemeCol_ButtonHovered, C_ACCENT_HOVER)
            dpg.add_theme_color(dpg.mvThemeCol_ButtonActive, C_ACCENT)
            dpg.add_theme_color(dpg.mvThemeCol_Text, C_TEXT)
            dpg.add_theme_color(dpg.mvThemeCol_TextDisabled, C_TEXT_MUTED)
            dpg.add_theme_color(dpg.mvThemeCol_ScrollbarBg, C_BG)
            dpg.add_theme_color(dpg.mvThemeCol_ScrollbarGrab, C_BORDER)
            dpg.add_theme_color(dpg.mvThemeCol_CheckMark, C_GREEN)
            dpg.add_theme_color(dpg.mvThemeCol_SliderGrab, C_ACCENT)
            dpg.add_theme_color(dpg.mvThemeCol_SliderGrabActive, C_ACCENT_HOVER)
            dpg.add_theme_color(dpg.mvThemeCol_InputTextCursor, C_ACCENT)
            dpg.add_theme_color(dpg.mvThemeCol_Separator, C_BORDER)

            # Style
            dpg.add_theme_style(dpg.mvStyleVar_FrameRounding, 8)
            dpg.add_theme_style(dpg.mvStyleVar_ChildRounding, 8)
            dpg.add_theme_style(dpg.mvStyleVar_PopupRounding, 8)
            dpg.add_theme_style(dpg.mvStyleVar_GrabRounding, 6)
            dpg.add_theme_style(dpg.mvStyleVar_FramePadding, 8, 6)
            dpg.add_theme_style(dpg.mvStyleVar_ItemSpacing, 8, 6)
            dpg.add_theme_style(dpg.mvStyleVar_WindowPadding, 12, 12)
            dpg.add_theme_style(dpg.mvStyleVar_Alpha, 1.0)
            dpg.add_theme_style(dpg.mvStyleVar_DisabledAlpha, 0.4)

    dpg.bind_theme(global_theme)


# ── Callbacks ────────────────────────────────────────────────────────

def _on_enhance():
    """Handle enhance button click."""
    prompt = dpg.get_value(TAG_INPUT).strip()
    if not prompt:
        _set_status("Please enter a prompt first")
        return

    # Disable button
    dpg.configure_item(TAG_ENHANCE_BTN, enabled=False)
    dpg.set_value(TAG_ENHANCE_BTN, "⏳ Enhancing...")
    _set_status("Enhancing prompt...")

    try:
        # Get domain selection
        domain_val = dpg.get_value(TAG_DOMAIN)
        domain = None if domain_val == "auto" else domain_val

        # Get method toggle
        use_llm = dpg.get_value(TAG_METHOD_TOGGLE)

        # Run enhancement
        result = enhancer.enhance(
            prompt,
            use_llm=use_llm,
            llm_config=enhancer.LLMConfig(),
            domain=domain,
        )

        # Display result
        dpg.set_value(TAG_OUTPUT, result.enhanced_prompt)

        # Update badges
        dom_color = C_DOMAIN_COLORS.get(result.domain, C_TEXT_MUTED)
        dpg.configure_item(TAG_DOMAIN_BADGE, color=dom_color)
        method_label = "LLM" if result.method == "llm" else "Template"
        method_color = C_GREEN if result.method == "llm" else C_ORANGE
        dpg.set_value(TAG_DOMAIN_BADGE, f"[{result.domain.upper()}]")
        dpg.set_value(TAG_METHOD_BADGE, f"[{method_label}]")
        dpg.configure_item(TAG_METHOD_BADGE, color=method_color)

        # Sync domain dropdown if auto
        if domain is None:
            dpg.set_value(TAG_DOMAIN, result.domain)

        _set_status(f"✓ Enhanced — {result.method.upper()} · {len(result.sections)} sections")

        if use_llm and result.method == "template":
            _set_status("⚡ LLM unavailable — used template fallback")

    except Exception as ex:
        _set_status(f"✗ Error: {ex}")

    finally:
        dpg.configure_item(TAG_ENHANCE_BTN, enabled=True)
        dpg.set_value(TAG_ENHANCE_BTN, "✨ Enhance")


def _on_clear():
    """Clear input and output."""
    dpg.set_value(TAG_INPUT, "")
    dpg.set_value(TAG_OUTPUT, "")
    dpg.set_value(TAG_DOMAIN_BADGE, "[—]")
    dpg.set_value(TAG_METHOD_BADGE, "[—]")
    dpg.configure_item(TAG_DOMAIN_BADGE, color=C_TEXT_MUTED)
    dpg.configure_item(TAG_METHOD_BADGE, color=C_TEXT_MUTED)
    _set_status("Cleared — ready for a new prompt")


def _on_copy():
    """Copy output to clipboard."""
    text = dpg.get_value(TAG_OUTPUT)
    if text.strip():
        dpg.set_clipboard_text(text)
        _set_status("✓ Copied to clipboard!")
    else:
        _set_status("Nothing to copy")


def _on_domain_change(sender, app_data):
    """Handle domain dropdown change."""
    val = app_data
    if val == "auto":
        _set_status("Domain: auto-detect")
    else:
        _set_status(f"Domain: {val}")


def _on_toggle_change(sender, app_data):
    """Handle method toggle change."""
    if app_data:
        _set_status("LLM mode — falls back to template if unavailable")
    else:
        _set_status("Template mode — no LLM required")


def _set_status(text: str):
    """Update status bar."""
    dpg.set_value(TAG_STATUS, text)


# ── Build UI ─────────────────────────────────────────────────────────

def build_ui():
    """Build the complete DearPyGui interface."""
    domain_items = [f"{k}|{v}" for k, v in DOMAIN_OPTIONS]

    with dpg.window(
        label="🤠 Prompt Enhancer",
        tag="main_window",
        width=1100,
        height=760,
        no_resize=False,
        no_move=False,
        no_collapse=True,
        on_close=lambda: dpg.stop_dearpygui(),
    ):
        # ── Two-column layout ──
        with dpg.group(horizontal=True):
            # ── Left: Input Panel ──
            with dpg.child_window(width=380, height=-60, border=True):
                dpg.add_text("📝 Your Prompt", color=C_TEXT_MUTED)
                dpg.add_spacing()

                dpg.add_input_text(
                    tag=TAG_INPUT,
                    multiline=True,
                    default_value="",
                    width=-1,
                    height=220,
                    hint="Enter your lazy prompt here...",
                    callback=lambda s, a: None,
                )

                dpg.add_spacing(count=2)

                dpg.add_text("🎯 Prompt Category", color=C_TEXT_MUTED)
                dpg.add_combo(
                    tag=TAG_DOMAIN,
                    items=domain_items,
                    default_value="auto|Auto-detect",
                    width=-1,
                    callback=_on_domain_change,
                )

                dpg.add_spacing(count=2)
                dpg.add_separator()
                dpg.add_spacing(count=2)

                # Buttons row
                with dpg.group(horizontal=True):
                    dpg.add_button(label="🗑 Clear", callback=_on_clear, width=0)
                    dpg.add_spacing(width=8)
                    dpg.add_button(
                        tag=TAG_ENHANCE_BTN,
                        label="✨ Enhance",
                        callback=_on_enhance,
                        width=0,
                    )

                dpg.add_spacing(count=2)

                # LLM toggle
                with dpg.group(horizontal=True):
                    dpg.add_checkbox(
                        tag=TAG_METHOD_TOGGLE,
                        default_value=True,
                        callback=_on_toggle_change,
                    )
                    with dpg.group():
                        dpg.add_text("LLM Enhancement", color=C_TEXT)
                        dpg.add_text(
                            "Uses LM Studio, falls back to template",
                            color=C_TEXT_MUTED,
                        )

                dpg.add_spacing(count=2)
                dpg.add_separator()
                dpg.add_spacing(count=2)

                # Quick copy button
                dpg.add_button(label="📋 Copy Result", callback=_on_copy, width=-1)

            # ── Right: Output Panel ──
            with dpg.child_window(width=-1, height=-60, border=True):
                # Badges row
                with dpg.group(horizontal=True):
                    dpg.add_text(tag=TAG_DOMAIN_BADGE, default_value="[—]", color=C_TEXT_MUTED)
                    dpg.add_spacing(width=12)
                    dpg.add_text(tag=TAG_METHOD_BADGE, default_value="[—]", color=C_TEXT_MUTED)

                dpg.add_spacing()

                dpg.add_input_text(
                    tag=TAG_OUTPUT,
                    multiline=True,
                    default_value="Your enhanced prompt will appear here...",
                    width=-1,
                    height=-1,
                    readonly=True,
                )

        # ── Status bar ──
        dpg.add_spacing(count=2)
        dpg.add_separator()
        with dpg.group(horizontal=True):
            dpg.add_text(tag=TAG_STATUS, default_value="Ready — enter a prompt and click Enhance", color=C_TEXT_MUTED)
            dpg.add_spacing(width=-1)
            dpg.add_text("Ctrl+Enter to enhance", color=C_TEXT_MUTED)

    # Set initial focus
    dpg.focus_item(TAG_INPUT)


# ── Entry point ──────────────────────────────────────────────────────

def main():
    """Run the DearPyGui application."""
    dpg.create_context()
    setup_dark_theme()
    dpg.create_viewport(title="🤠 Prompt Enhancer", width=1100, height=760, min_width=800, min_height=600)
    dpg.set_viewport_small_icon("🐍")
    dpg.set_viewport_large_icon("🐍")

    build_ui()

    dpg.setup_dearpygui()
    dpg.show_viewport()
    dpg.start_dearpygui()
    dpg.destroy_context()


if __name__ == "__main__":
    main()