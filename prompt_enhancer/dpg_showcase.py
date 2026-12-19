"""
DearPyGui Feature Showcase — a visual tour of every major DPG capability.

Run with:
    python -m prompt_enhancer.dpg_showcase
    # or after install: prompt-enhancer-showcase
"""

import math
import random
from collections import deque

import dearpygui.dearpygui as dpg

# ═══════════════════════════════════════════════════════════════════════
# Theme
# ═══════════════════════════════════════════════════════════════════════

C_SURFACE = (22, 27, 34)
C_BG = (13, 17, 23)
C_TEXT = (230, 237, 243)
C_MUTED = (139, 148, 158)
C_ACCENT = (88, 166, 255)
C_GREEN = (63, 185, 80)
C_ORANGE = (210, 153, 34)
C_RED = (248, 81, 73)
C_PINK = (247, 120, 186)
C_PURPLE = (188, 140, 255)
C_CYAN = (86, 212, 221)

WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 900


def setup_theme():
    with dpg.theme() as theme:
        with dpg.theme_component(dpg.mvAll):
            dpg.add_theme_color(dpg.mvThemeCol_WindowBg, C_SURFACE)
            dpg.add_theme_color(dpg.mvThemeCol_ChildBg, C_BG)
            dpg.add_theme_color(dpg.mvThemeCol_PopupBg, C_SURFACE)
            dpg.add_theme_color(dpg.mvThemeCol_Border, (48, 54, 61))
            dpg.add_theme_color(dpg.mvThemeCol_FrameBg, C_BG)
            dpg.add_theme_color(dpg.mvThemeCol_FrameBgHovered, (28, 35, 51))
            dpg.add_theme_color(dpg.mvThemeCol_FrameBgActive, C_ACCENT)
            dpg.add_theme_color(dpg.mvThemeCol_TitleBg, C_BG)
            dpg.add_theme_color(dpg.mvThemeCol_TitleBgActive, C_SURFACE)
            dpg.add_theme_color(dpg.mvThemeCol_MenuBarBg, C_BG)
            dpg.add_theme_color(dpg.mvThemeCol_Header, (28, 35, 51))
            dpg.add_theme_color(dpg.mvThemeCol_HeaderHovered, (48, 54, 61))
            dpg.add_theme_color(dpg.mvThemeCol_Button, C_ACCENT)
            dpg.add_theme_color(dpg.mvThemeCol_ButtonHovered, (121, 192, 255))
            dpg.add_theme_color(dpg.mvThemeCol_ButtonActive, C_ACCENT)
            dpg.add_theme_color(dpg.mvThemeCol_Text, C_TEXT)
            dpg.add_theme_color(dpg.mvThemeCol_TextDisabled, C_MUTED)
            dpg.add_theme_color(dpg.mvThemeCol_ScrollbarBg, C_BG)
            dpg.add_theme_color(dpg.mvThemeCol_ScrollbarGrab, (48, 54, 61))
            dpg.add_theme_color(dpg.mvThemeCol_CheckMark, C_GREEN)
            dpg.add_theme_color(dpg.mvThemeCol_SliderGrab, C_ACCENT)
            dpg.add_theme_color(dpg.mvThemeCol_SliderGrabActive, C_ACCENT)
            dpg.add_theme_color(dpg.mvThemeCol_Separator, (48, 54, 61))
            dpg.add_theme_color(dpg.mvThemeCol_PlotLines, C_ACCENT)
            dpg.add_theme_color(dpg.mvThemeCol_PlotHistogram, C_GREEN)
            dpg.add_theme_color(dpg.mvThemeCol_TableBorderStrong, (48, 54, 61))
            dpg.add_theme_color(dpg.mvThemeCol_TableBorderLight, (38, 44, 51))
            dpg.add_theme_color(dpg.mvThemeCol_TableHeaderBg, C_BG)
            dpg.add_theme_color(dpg.mvThemeCol_TableRowBg, C_SURFACE)
            dpg.add_theme_color(dpg.mvThemeCol_TableRowBgAlt, (19, 24, 30))

            dpg.add_theme_style(dpg.mvStyleVar_FrameRounding, 6)
            dpg.add_theme_style(dpg.mvStyleVar_FramePadding, 8, 5)
            dpg.add_theme_style(dpg.mvStyleVar_ItemSpacing, 8, 5)
            dpg.add_theme_style(dpg.mvStyleVar_WindowPadding, 10, 10)
            dpg.add_theme_style(dpg.mvStyleVar_ChildRounding, 6)
            dpg.add_theme_style(dpg.mvStyleVar_GrabRounding, 4)
            dpg.add_theme_style(dpg.mvStyleVar_ScrollbarSize, 10)
            dpg.add_theme_style(dpg.mvStyleVar_TabRounding, 4)

    dpg.bind_theme(theme)


# ═══════════════════════════════════════════════════════════════════════
# Helpers
# ═══════════════════════════════════════════════════════════════════════

def section_title(text: str, color=C_CYAN):
    """Add a coloured section title."""
    dpg.add_text(text, color=color)
    dpg.add_separator()
    dpg.add_spacer(height=10)


def info_row(label: str, tag: str):
    """Label + value pair for status displays."""
    with dpg.group(horizontal=True):
        dpg.add_text(f"{label}:", color=C_MUTED)
        dpg.add_text(tag=tag, default_value="—", color=C_TEXT)


# ═══════════════════════════════════════════════════════════════════════
# Window Builders
# ═══════════════════════════════════════════════════════════════════════

def build_menu_bar():
    """Full menu bar with submenus, items, separators, and shortcuts."""
    with dpg.viewport_menu_bar():
        # ── File ──
        with dpg.menu(label="File"):
            dpg.add_menu_item(label="New Project", shortcut="Ctrl+N",
                              callback=lambda: dpg.set_value("status_text", "File > New Project"))
            dpg.add_menu_item(label="Open...", shortcut="Ctrl+O",
                              callback=lambda: dpg.set_value("status_text", "File > Open"))
            dpg.add_menu_item(label="Save", shortcut="Ctrl+S",
                              callback=lambda: dpg.set_value("status_text", "File > Saved!"))
            dpg.add_menu_item(label="Save As...", shortcut="Ctrl+Shift+S",
                              callback=lambda: dpg.set_value("status_text", "File > Save As..."))
            dpg.add_separator()
            dpg.add_menu_item(label="Exit", shortcut="Alt+F4",
                              callback=lambda: dpg.stop_dearpygui())

        # ── Edit ──
        with dpg.menu(label="Edit"):
            dpg.add_menu_item(label="Undo", shortcut="Ctrl+Z")
            dpg.add_menu_item(label="Redo", shortcut="Ctrl+Y")
            dpg.add_separator()
            dpg.add_menu_item(label="Cut", shortcut="Ctrl+X")
            dpg.add_menu_item(label="Copy", shortcut="Ctrl+C")
            dpg.add_menu_item(label="Paste", shortcut="Ctrl+V")
            dpg.add_separator()
            with dpg.menu(label="Preferences"):
                dpg.add_menu_item(label="Theme > Dark")
                dpg.add_menu_item(label="Theme > Light")
                dpg.add_menu_item(label="Reset Defaults")

        # ── View ──
        with dpg.menu(label="View"):
            dpg.add_menu_item(label="Toggle Sidebar",
                              callback=lambda: dpg.set_value("status_text", "View: toggled"))
            dpg.add_menu_item(label="Fullscreen", shortcut="F11",
                              callback=lambda: dpg.set_value("status_text", "View: fullscreen"))
            dpg.add_separator()
            with dpg.menu(label="Windows"):
                dpg.add_menu_item(label="Controls", callback=lambda: dpg.show_item("win_controls"))
                dpg.add_menu_item(label="Plotting", callback=lambda: dpg.show_item("win_plot"))
                dpg.add_menu_item(label="Drawing", callback=lambda: dpg.show_item("win_draw"))
                dpg.add_menu_item(label="Table", callback=lambda: dpg.show_item("win_table"))
                dpg.add_menu_item(label="Node Editor", callback=lambda: dpg.show_item("win_nodes"))

        # ── Tools ──
        with dpg.menu(label="Tools"):
            dpg.add_menu_item(label="Style Editor", callback=lambda: dpg.show_style_editor())
            dpg.add_menu_item(label="Metrics", callback=lambda: dpg.show_metrics())
            dpg.add_menu_item(label="Debug", callback=lambda: dpg.show_debug())
            dpg.add_menu_item(label="Documentation", callback=lambda: dpg.show_documentation())
            dpg.add_separator()
            dpg.add_menu_item(label="ImGui Demo", callback=lambda: dpg.show_imgui_demo())
            dpg.add_menu_item(label="ImPlot Demo", callback=lambda: dpg.show_implot_demo())

        # ── Help ──
        with dpg.menu(label="Help"):
            dpg.add_menu_item(label="About DearPyGui",
                              callback=lambda: dpg.set_value("status_text",
                                                             "DearPyGui v1.1.4 • GPU-Accelerated GUI"))
            dpg.add_menu_item(label="Documentation",
                              callback=lambda: dpg.set_value("status_text",
                                                             "https://dearpygui.readthedocs.io"))


def build_controls_window():
    """Showcase all basic input/control widgets."""
    with dpg.window(label="🎛 Controls", tag="win_controls",
                    width=420, height=500, pos=(10, 30), no_close=True):
        section_title("Input Widgets", C_ACCENT)

        # Text input
        dpg.add_text("Text Input (single line)", color=C_MUTED)
        dpg.add_input_text(label="Name", hint="Enter your name...", width=-1,
                           callback=lambda s, a: dpg.set_value("status_text", f"Name: {a}"))
        dpg.add_spacer()

        dpg.add_text("Text Input (multiline)", color=C_MUTED)
        dpg.add_input_text(label="Message", multiline=True, height=80, width=-1,
                           default_value="This is a\nmultiline text input.")
        dpg.add_spacer()

        # Combo / Dropdown
        dpg.add_text("Dropdown / Combo Box", color=C_MUTED)
        dpg.add_combo(items=["option_a|Option A", "option_b|Option B",
                             "option_c|Option C", "option_d|Option D"],
                      default_value="option_a|Option A", width=-1,
                      callback=lambda s, a: dpg.set_value("status_text", f"Selected: {a}"))
        dpg.add_spacer()

        # Radio buttons
        dpg.add_text("Radio Buttons", color=C_MUTED)
        dpg.add_radio_button(items=["Easy", "Medium", "Hard", "Expert"],
                             default_value="Easy", horizontal=True,
                             callback=lambda s, a: dpg.set_value("status_text", f"Difficulty: {a}"))
        dpg.add_spacer()

        # Checkboxes
        dpg.add_text("Checkboxes / Toggles", color=C_MUTED)
        with dpg.group(horizontal=True):
            dpg.add_checkbox(label="Option 1", default_value=True)
            dpg.add_checkbox(label="Option 2", default_value=False)
            dpg.add_checkbox(label="Option 3", default_value=True)
        dpg.add_spacer()

        # List box
        dpg.add_text("List Box", color=C_MUTED)
        dpg.add_listbox(items=["Item Alpha", "Item Beta", "Item Gamma",
                               "Item Delta", "Item Epsilon"],
                        num_items=4, width=-1,
                        callback=lambda s, a: dpg.set_value("status_text", f"List: {a}"))

        dpg.add_spacer(height=10)
        section_title("Numeric Inputs", C_GREEN)

        # Sliders
        dpg.add_text("Sliders", color=C_MUTED)
        dpg.add_slider_float(label="Float", default_value=0.5, min_value=0.0,
                             max_value=1.0, width=-1,
                             callback=lambda s, a: dpg.set_value("status_text",
                                                                 f"Float: {a:.3f}"))
        dpg.add_slider_int(label="Int", default_value=50, min_value=0,
                           max_value=100, width=-1,
                           callback=lambda s, a: dpg.set_value("status_text",
                                                               f"Int: {a}"))
        dpg.add_slider_floatx(label="Range (multi)", default_value=(0.2, 0.8),
                              min_value=0.0, max_value=1.0, width=-1)
        dpg.add_spacer()

        # Drag inputs
        dpg.add_text("Drag Inputs", color=C_MUTED)
        with dpg.group(horizontal=True):
            dpg.add_drag_float(label="X", default_value=0.0, speed=0.1, width=100)
            dpg.add_drag_float(label="Y", default_value=0.0, speed=0.1, width=100)
            dpg.add_drag_float(label="Z", default_value=0.0, speed=0.1, width=100)
        dpg.add_spacer()

        dpg.add_text("3D Slider", color=C_MUTED)
        dpg.add_3d_slider(default_value=(0.0, 0.0, 0.0), max_x=1.0, max_y=1.0, width=-1)

        dpg.add_spacer(height=10)
        section_title("Color & Date", C_PURPLE)

        # Color picker
        with dpg.group(horizontal=True):
            dpg.add_color_edit(label="Color", default_value=(88, 166, 255, 255),
                               width=150, no_alpha=False,
                               callback=lambda s, a: dpg.set_value("status_text",
                                                                   f"Color: RGB{a[:3]}"))
            dpg.add_color_button(label="Color Button", default_value=(63, 185, 80, 255),
                                 callback=lambda: dpg.set_value("status_text", "Color picked"))

        dpg.add_spacer()
        dpg.add_date_picker(label="Date Picker",
                            callback=lambda s, a: dpg.set_value("status_text",
                                                                f"Date: {a}"))


def build_buttons_window():
    """Showcase all button types."""
    with dpg.window(label="🔘 Buttons & Progress", tag="win_buttons",
                    width=420, height=360, pos=(10, 540), no_close=True):
        section_title("Button Types", C_ACCENT)

        with dpg.group(horizontal=True):
            dpg.add_button(label="Default", width=90,
                           callback=lambda: dpg.set_value("status_text", "Default button"))
            dpg.add_button(label="Small", width=70, height=25,
                           callback=lambda: dpg.set_value("status_text", "Small button"))
            dpg.add_button(label="◉ With Icon", width=120,
                           callback=lambda: dpg.set_value("status_text", "Icon button"))

        dpg.add_spacer()

        with dpg.group(horizontal=True):
            dpg.add_button(label="✅ Success", width=110,
                           callback=lambda: dpg.set_value("status_text", "Success!"))
            dpg.add_button(label="⚠️ Warning", width=110,
                           callback=lambda: dpg.set_value("status_text", "Warning!"))
            dpg.add_button(label="❌ Danger", width=110,
                           callback=lambda: dpg.set_value("status_text", "Danger!"))

        dpg.add_spacer()
        dpg.add_color_button(label="🎨 Color Button", default_value=(88, 166, 255, 255),
                             width=-1, callback=lambda: dpg.set_value("status_text", "Color button!"))
        dpg.add_spacer()

        # Progress
        section_title("Progress Indicators", C_GREEN)

        dpg.add_text("Determinate Progress", color=C_MUTED)
        dpg.add_progress_bar(tag="progress_det", default_value=0.0, width=-1)
        dpg.add_spacer()

        dpg.add_text("Loading Simulation", color=C_MUTED)
        with dpg.group(horizontal=True):
            dpg.add_progress_bar(tag="progress_indet", default_value=0.0, width=-1)
            dpg.add_button(label="▶ Start", callback=lambda: setattr(
                __import__('builtins'), '_loading', True))


def build_plot_window():
    """Showcase ImPlot charting."""
    with dpg.window(label="📈 Plots & Charts", tag="win_plot",
                    width=540, height=520, pos=(440, 30), no_close=True):
        section_title("Line Plot", C_GREEN)

        # Generate data
        n = 100
        x_data = [i * 0.1 for i in range(n)]
        sin_data = [math.sin(i * 0.2) + math.sin(i * 0.05) * 0.5 for i in range(n)]
        cos_data = [math.cos(i * 0.15) * 0.8 + math.sin(i * 0.08) * 0.3 for i in range(n)]

        with dpg.plot(label="Trigonometric Functions", height=180, width=-1):
            dpg.add_plot_legend()
            dpg.add_plot_axis(dpg.mvXAxis, label="Time (s)")
            with dpg.plot_axis(dpg.mvYAxis, label="Amplitude"):
                dpg.add_line_series(x_data, sin_data, label="sin(x)")
                dpg.add_line_series(x_data, cos_data, label="cos(x)")

        dpg.add_spacer()

        section_title("Bar Chart & Scatter", C_ORANGE)

        categories = list(range(8))
        values = [random.uniform(1, 10) for _ in range(8)]
        scatter_x = [random.uniform(0, 10) for _ in range(30)]
        scatter_y = [random.uniform(0, 10) for _ in range(30)]

        with dpg.plot(label="Data Visualization", height=180, width=-1):
            dpg.add_plot_legend()
            dpg.add_plot_axis(dpg.mvXAxis, label="Category")
            with dpg.plot_axis(dpg.mvYAxis, label="Value"):
                dpg.add_bar_series(categories, values, label="Sales", weight=0.6)
                dpg.add_scatter_series(scatter_x, scatter_y, label="Samples")

        dpg.add_spacer()
        section_title("Stem & Shade", C_PINK)

        stem_n = 50
        stem_x = [i * 0.2 for i in range(stem_n)]
        stem_y = [math.sin(i * 0.3) * math.exp(-i * 0.03) for i in range(stem_n)]

        with dpg.plot(label="Damped Oscillation", height=150, width=-1):
            dpg.add_plot_legend()
            dpg.add_plot_axis(dpg.mvXAxis, label="Time")
            with dpg.plot_axis(dpg.mvYAxis, label="Amplitude"):
                dpg.add_stem_series(stem_x, stem_y, label="Damped")
                dpg.add_shade_series(stem_x, stem_y, label="Envelope")


def build_drawing_window():
    """Showcase the DearPyGui Drawing API."""
    with dpg.window(label="🎨 Drawing Canvas", tag="win_draw",
                    width=540, height=430, pos=(440, 560), no_close=True):
        section_title("2D Drawing Primitives", C_PURPLE)

        with dpg.drawlist(width=-1, height=320):
            # Grid
            for i in range(0, 500, 30):
                dpg.draw_line((i, 0), (i, 300), color=(30, 36, 44, 100), thickness=1)
                dpg.draw_line((0, i), (500, i), color=(30, 36, 44, 100), thickness=1)

            # Shapes
            dpg.draw_rectangle((20, 20), (100, 100), color=C_ACCENT,
                               thickness=2, fill=(88, 166, 255, 60))
            dpg.draw_circle((180, 60), 40, color=C_GREEN,
                            thickness=2, fill=(63, 185, 80, 60))
            dpg.draw_triangle((260, 100), (300, 20), (340, 100),
                              color=C_ORANGE, thickness=2, fill=(210, 153, 34, 60))
            dpg.draw_polygon([(370, 20), (420, 40), (420, 80), (370, 100)],
                             color=C_PINK, thickness=2, fill=(247, 120, 186, 60))

            # Lines & curves
            dpg.draw_line((20, 140), (200, 180), color=C_ACCENT, thickness=3)
            dpg.draw_arrow((220, 160), (380, 140), color=C_GREEN, thickness=2, size=12)
            dpg.draw_bezier_cubic((20, 240), (100, 150), (300, 300), (480, 220),
                                  color=C_CYAN, thickness=2)

            # Text
            dpg.draw_text((20, 270), "Shapes", color=C_TEXT, size=14)
            dpg.draw_text((180, 270), "Curves", color=C_CYAN, size=14)
            dpg.draw_text((370, 270), "Polygons", color=C_PINK, size=14)


def build_table_window():
    """Showcase DPG tables."""
    with dpg.window(label="📊 Data Table", tag="win_table",
                    width=540, height=340, pos=(990, 30), no_close=True):
        section_title("Sortable Table with Data", C_ORANGE)

        with dpg.table(tag="showcase_table", header_row=True,
                       borders_innerH=True, borders_outerH=True,
                       borders_innerV=True, borders_outerV=True,
                       resizable=True, reorderable=True, sortable=True,
                       row_background=True, width=-1, height=220):

            dpg.add_table_column(label="Product", width_stretch=True)
            dpg.add_table_column(label="Category", width_fixed=True, init_width_or_weight=120)
            dpg.add_table_column(label="Price", width_fixed=True, init_width_or_weight=80)
            dpg.add_table_column(label="Stock", width_fixed=True, init_width_or_weight=70)
            dpg.add_table_column(label="Rating", width_fixed=True, init_width_or_weight=70)

            products = [
                ("Quantum Widget", "Electronics", "$249.99", "142", "4.8★"),
                ("Nano Drone X2", "Drones", "$899.00", "38", "4.6★"),
                ("Cyber Glasses", "Wearables", "$159.00", "215", "3.9★"),
                ("AI Speaker Pro", "Audio", "$349.50", "89", "4.7★"),
                ("Smart Plant Pot", "IoT", "$79.99", "512", "4.2★"),
                ("Holo Display", "Display", "$1,299.00", "17", "4.9★"),
                ("Biometric Lock", "Security", "$199.00", "73", "4.4★"),
                ("Solar Charger 2", "Accessories", "$49.99", "891", "4.1★"),
            ]

            for prod, cat, price, stock, rating in products:
                with dpg.table_row():
                    dpg.add_text(prod)
                    dpg.add_text(cat)
                    dpg.add_text(price)
                    dpg.add_text(stock)
                    dpg.add_text(rating)

        dpg.add_spacer()
        info_row("Rows", "table_rows")
        info_row("Columns", "table_cols")
        dpg.set_value("table_rows", "8")
        dpg.set_value("table_cols", "5")


def build_nodes_window():
    """Showcase the node editor."""
    with dpg.window(label="🔗 Node Editor", tag="win_nodes",
                    width=540, height=360, pos=(990, 380), no_close=True):
        section_title("Visual Node Graph", C_PINK)

        def link_callback(sender, app_data):
            dpg.add_node_link(app_data[0], app_data[1], parent=sender)

        def delink_callback(sender, app_data):
            dpg.delete_item(app_data)

        with dpg.node_editor(tag="node_editor_showcase",
                             callback=link_callback,
                             delink_callback=delink_callback,
                             width=-1, height=260):

            # Input node
            with dpg.node(label="Input Data", tag="input_node", pos=(20, 40)):
                with dpg.node_attribute(tag="input_val", attribute_type=dpg.mvNode_Attr_Static):
                    dpg.add_text("Raw Sensor Data", color=C_MUTED)
                with dpg.node_attribute(tag="input_out", attribute_type=dpg.mvNode_Attr_Output):
                    dpg.add_text("► Output", color=C_GREEN)

            # Process node
            with dpg.node(label="Process", tag="process_node", pos=(220, 30)):
                with dpg.node_attribute(tag="proc_in", attribute_type=dpg.mvNode_Attr_Input):
                    dpg.add_text("◄ Input", color=C_ACCENT)
                with dpg.node_attribute(tag="proc_params", attribute_type=dpg.mvNode_Attr_Static):
                    dpg.add_text("Parameters", color=C_MUTED)
                    dpg.add_input_float(label="Threshold", default_value=0.5, width=120)
                    dpg.add_combo(items=["smooth|Smooth", "normalize|Normalize", "fft|FFT"],
                                  default_value="smooth|Smooth", width=120)
                with dpg.node_attribute(tag="proc_out", attribute_type=dpg.mvNode_Attr_Output):
                    dpg.add_text("► Filtered", color=C_ORANGE)

            # Output node
            with dpg.node(label="Display", tag="display_node", pos=(440, 60)):
                with dpg.node_attribute(tag="disp_in", attribute_type=dpg.mvNode_Attr_Input):
                    dpg.add_text("◄ Result", color=C_PINK)
                with dpg.node_attribute(tag="disp_static", attribute_type=dpg.mvNode_Attr_Static):
                    dpg.add_progress_bar(default_value=0.75, width=120)
                    dpg.add_text("Signal Strength: 75%", color=C_GREEN)


def build_tabs_window():
    """Showcase tab bars, collapsing headers, tooltips."""
    with dpg.window(label="📑 Tabs & More", tag="win_tabs",
                    width=420, height=360, pos=(10, 910), no_close=True):
        section_title("Tab Bar", C_CYAN)

        with dpg.tab_bar():
            with dpg.tab(label="Tab A"):
                dpg.add_text("Content of Tab A", color=C_ACCENT)
                dpg.add_spacer()
                with dpg.group(horizontal=True):
                    dpg.add_button(label="Action A1", width=120)
                    dpg.add_button(label="Action A2", width=120)

            with dpg.tab(label="Tab B"):
                dpg.add_text("Content of Tab B", color=C_GREEN)
                dpg.add_spacer()
                dpg.add_slider_float(label="Parameter", default_value=0.5, width=-1)
                dpg.add_checkbox(label="Enable Feature", default_value=True)

            with dpg.tab(label="Tab C"):
                dpg.add_text("Content of Tab C", color=C_ORANGE)
                dpg.add_spacer()
                dpg.add_radio_button(items=["View 1", "View 2", "View 3"],
                                     horizontal=True)

        dpg.add_spacer(height=10)
        section_title("Collapsing Headers", C_ACCENT)

        with dpg.collapsing_header(label="▶ System Info", default_open=False):
            info_row("Version", "sys_ver")
            info_row("Uptime", "sys_uptime")
            info_row("Memory", "sys_mem")
            dpg.set_value("sys_ver", "1.0.0 (build 2024)")
            dpg.set_value("sys_uptime", "14d 6h 32m")
            dpg.set_value("sys_mem", "7.2 GB / 16.0 GB")

        with dpg.collapsing_header(label="▶ Network Status", default_open=False):
            info_row("Status", "net_status")
            info_row("IP", "net_ip")
            info_row("Latency", "net_latency")
            dpg.set_value("net_status", "Connected")
            dpg.set_value("net_ip", "192.168.1.42")
            dpg.set_value("net_latency", "12ms")

        with dpg.collapsing_header(label="▶ Active Tasks", default_open=False):
            dpg.add_text("• Data pipeline sync  [running]", color=C_GREEN)
            dpg.add_text("• Model inference      [running]", color=C_GREEN)
            dpg.add_text("• Backup cron job      [idle]", color=C_MUTED)
            dpg.add_text("• Report generation    [complete]", color=C_GREEN)

        dpg.add_spacer(height=10)
        section_title("Tooltips", C_PURPLE)

        with dpg.group(horizontal=True):
            for label, tip in [
                ("Hover me", "This is a basic tooltip!"),
                ("⋮ Info", "Detailed information\ncan span multiple lines\nwith useful context."),
                ("⚠️ Caution", "This action cannot be undone."),
            ]:
                item = dpg.add_button(label=label, width=110)
                with dpg.tooltip(parent=item):
                    dpg.add_text(tip, color=C_CYAN)


def build_status_bar():
    """Global status bar at the bottom of the main window."""
    with dpg.window(label="Status Bar", tag="status_bar_win",
                    width=-1, height=40, pos=(0, 920),
                    no_title_bar=True, no_move=True, no_resize=True,
                    no_collapse=True, no_close=True, no_scrollbar=True):
        with dpg.group(horizontal=True):
            dpg.add_text(tag="status_text", default_value="🟢 Ready — explore the showcase!",
                         color=C_TEXT)
            dpg.add_spacer(width=-1)
            dpg.add_text("FPS: —", tag="fps_display", color=C_MUTED)
            dpg.add_spacer(width=12)
            dpg.add_text("DPG Feature Showcase v1.0", color=C_MUTED)


# ═══════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════

def main():
    dpg.create_context()
    setup_theme()
    dpg.create_viewport(title="🎨 DearPyGui Feature Showcase",
                         width=WINDOW_WIDTH, height=WINDOW_HEIGHT,
                         min_width=1000, min_height=700,
                         small_icon="🔧", large_icon="🔧")

    build_menu_bar()
    build_controls_window()
    build_buttons_window()
    build_plot_window()
    build_drawing_window()
    build_table_window()
    build_nodes_window()
    build_tabs_window()
    build_status_bar()

    dpg.setup_dearpygui()
    dpg.show_viewport()
    dpg.start_dearpygui()
    dpg.destroy_context()


if __name__ == "__main__":
    main()