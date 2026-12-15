#!/usr/bin/env python3
"""Builds Word Wizard's auth emails (supabase/templates/*.html) from one layout.

Run from the repo root: python3 tool/email/build_templates.py
The output is committed; config.toml points Supabase at it, and
tool/launch/supabase_auth_config.py pushes the same files to a hosted
project. Go template variables ({{ .Token }} …) are Supabase's.

Email clients ignore <style> blocks and modern CSS, so everything is
inline, laid out with tables, and readable with images blocked.
"""
import html
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "supabase" / "templates"
SITE = "https://wordwizard.wcgill.com"

PAPER, CARD, INK, MUTED, ACCENT, GREEN, RULE = (
    "#E9EAE0", "#FFFFFF", "#1E2A22", "#5B6559", "#8A5A22", "#35604F", "#DADBD0")
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"
SERIF = "Georgia,'Times New Roman',serif"


def code_block(label):
    return f"""
          <tr><td style="padding:8px 32px 4px;font:14px/1.5 {FONT};color:{MUTED};">{label}</td></tr>
          <tr><td align="center" style="padding:8px 32px 20px;">
            <div style="display:inline-block;padding:14px 12px 14px 22px;border-radius:12px;background:{PAPER};border:1px solid {RULE};font:700 32px/1 'SFMono-Regular',Menlo,Consolas,monospace;letter-spacing:10px;color:{INK};">{{{{ .Token }}}}</div>
          </td></tr>"""


def button(label, url="{{ .ConfirmationURL }}"):
    return f"""
          <tr><td align="center" style="padding:4px 32px 8px;">
            <a href="{url}" style="display:inline-block;padding:13px 26px;border-radius:999px;background:{GREEN};color:#FFFFFF;font:600 15px/1 {FONT};text-decoration:none;">{label}</a>
          </td></tr>"""


def para(text, size=15, color=INK, pad="8px 32px"):
    return f"""
          <tr><td style="padding:{pad};font:{size}px/1.55 {FONT};color:{color};">{text}</td></tr>"""


def page(preheader, heading, body, why):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light only">
<title>{html.escape(heading)}</title>
</head>
<body style="margin:0;padding:0;background:{PAPER};">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">{html.escape(preheader)}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{PAPER};">
  <tr><td align="center" style="padding:32px 12px;">
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:480px;">
      <tr><td align="center" style="padding:0 0 20px;">
        <a href="{SITE}" style="text-decoration:none;">
          <img src="{SITE}/logo.png" width="56" height="56" alt="" style="display:block;border:0;border-radius:14px;margin:0 auto 10px;">
          <span style="font:700 20px/1.2 {SERIF};color:{INK};letter-spacing:0.2px;">Word Wizard</span>
        </a>
      </td></tr>
      <tr><td style="background:{CARD};border-radius:18px;border:1px solid {RULE};">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0">
          <tr><td style="padding:28px 32px 4px;font:700 22px/1.3 {SERIF};color:{INK};">{heading}</td></tr>{body}
          <tr><td style="padding:16px 32px 28px;"><div style="border-top:1px solid {RULE};padding-top:16px;font:13px/1.5 {FONT};color:{MUTED};">{why}</div></td></tr>
        </table>
      </td></tr>
      <tr><td align="center" style="padding:20px 12px 0;font:12px/1.6 {FONT};color:{MUTED};">
        Word Wizard &middot; vocabulary, flashcards and crosswords<br>
        <a href="{SITE}" style="color:{ACCENT};text-decoration:none;">wordwizard.wcgill.com</a> &middot;
        <a href="{SITE}/privacy" style="color:{ACCENT};text-decoration:none;">Privacy</a> &middot;
        <a href="{SITE}/terms" style="color:{ACCENT};text-decoration:none;">Terms</a>
      </td></tr>
    </table>
  </td></tr>
</table>
</body>
</html>
"""


IGNORE = "If you didn't ask for this, you can ignore this email. Nobody can get into your account without the code."
ON_PHONE = "On the phone with Word Wizard installed? Tap the button instead of typing the code."

# name -> (subject, preheader, heading, body, footnote)
TEMPLATES = {
    "magic_link": (
        "Your Word Wizard sign-in code: {{ .Token }}",
        "Your code works for one hour.",
        "Your sign-in code",
        code_block("Enter this code in Word Wizard to sign in:")
        + para(ON_PHONE, 14, MUTED) + button("Sign in to Word Wizard")
        + para("The code works for one hour and only once.", 13, MUTED, "12px 32px 0"),
        IGNORE,
    ),
    "confirmation": (
        "Welcome to Word Wizard: your code is {{ .Token }}",
        "Confirm your email to finish creating your account.",
        "Welcome to Word Wizard",
        para("Confirm this email address to finish creating your account.")
        + code_block("Enter this code in the app:")
        + para(ON_PHONE, 14, MUTED) + button("Confirm my email"),
        "If you didn't create a Word Wizard account, ignore this email and no account will be made.",
    ),
    "invite": (
        "You're invited to Word Wizard",
        "Accept your invitation to Word Wizard.",
        "You're invited",
        para("You've been invited to a Word Wizard account. Open this on your phone with the app installed to accept.")
        + button("Accept the invitation"),
        "Not expecting this? You can ignore it.",
    ),
    "email_change": (
        "Confirm your new Word Wizard email: {{ .Token }}",
        "Confirm the change to your account's email.",
        "Confirm your new email",
        para("You asked to change your Word Wizard account's email from <b>{{ .Email }}</b> to <b>{{ .NewEmail }}</b>.")
        + code_block("Enter this code in the app to confirm:")
        + button("Confirm the change"),
        "Didn't ask for this? Ignore this email and your account keeps its current address.",
    ),
    "recovery": (
        "Reset your Word Wizard password",
        "A link to choose a new password.",
        "Reset your password",
        para("Someone asked to reset the password for <b>{{ .Email }}</b>.")
        + code_block("Your reset code:")
        + button("Choose a new password"),
        "If this wasn't you, ignore this email. Your password stays the same.",
    ),
    "reauthentication": (
        "Your Word Wizard confirmation code: {{ .Token }}",
        "Confirm it's you.",
        "Confirm it's you",
        code_block("Enter this code in Word Wizard to continue:"),
        "If you didn't ask for this code, someone may be trying to change your account. You can ignore this email.",
    ),
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    subjects = []
    for name, (subject, pre, heading, body, why) in TEMPLATES.items():
        (OUT / f"{name}.html").write_text(page(pre, heading, body, why))
        subjects.append(f"{name}\t{subject}")
    (OUT / "subjects.tsv").write_text("\n".join(subjects) + "\n")
    print(f"wrote {len(TEMPLATES)} templates to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
