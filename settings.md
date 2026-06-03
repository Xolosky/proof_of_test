---
app_name: "Proof of Test"
workspace_root: "C:/ZFILES/Proof_of_test"
sessions_folder: "C:/ZFILES/Proof_of_test/Sessions"
templates_folder: "C:/ZFILES/Proof_of_test/Templates"

default_tester: "Tester Name"
default_project: "Project Name"
default_application: "Web App"
default_result: "PASS"

capture:
  default_mode: "active_window"
  hotkey_capture: "ctrl+alt+shift+p"
  hotkey_stop: "ctrl+esc"
  image_extension: ".png"
  image_width_cm: 14
  last_fixed_region:
    x: 100
    y: 100
    width: 800
    height: 600

document:
  header_text: "PROOF OF TEST"
  footer_text: "Proof of Test"
  include_cover_page: false
  include_timestamps: true
  include_general_comment: true
  context_text: "This document contains the proof captured during the execution of the test session."

theme:
  primary_blue: "#00A3E0"
  deep_navy: "#003B5C"
  background: "#F5F7FA"
  surface: "#FFFFFF"
  text_main: "#1F2937"
  text_muted: "#6B7280"
  border: "#D9E2EC"
---

# Proof of Test Settings

This file controls the default behavior of the local Proof of Test application.

You can update the YAML values above to adjust folders, default tester, capture hotkeys, document text, and visual theme.

The app must not require the user to edit this file for normal use.
