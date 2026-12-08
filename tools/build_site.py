#!/usr/bin/env python3
"""Build the LiftLine marketing site (v2) into ../public.

Static HTML only: every page shares one head (title, description, canonical,
Open Graph/Twitter, JSON-LD), one header, one footer and one enquiry modal,
so SEO tags cannot drift between pages. Run after editing content:

    python3 tools/build_site.py

Content rule: describe only what the product does today. No vendor names in customer text, and keep the
hardware generic: never name the tablet or operating system (no iPad, Android, Apple) (Andrew, 1 Dec 2026).
Business claims (pricing, revenue share, Wi-Fi/CCTV) need Andrew's sign-off.
"""
import html
import json
import re
import pathlib
import textwrap

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUB = ROOT / "public"
SITE = "https://myliftline.com"
EMAIL = "hello@myliftline.com"
PHONE_DISPLAY = "020 7100 2222"
PHONE_TEL = "+442071002222"
CONSOLE = "https://app.myliftline.com/"
UPDATED = "2026-12-07"

# Real lift photos: Andrew will supply them. Until then each slot renders a
# clearly marked dashed placeholder (set False to hide every slot instead).
SHOW_PHOTO_PLACEHOLDERS = False
# Testimonial (Avantgarde Place has been asked). None = section hidden.
# Never invent a quote: fill with the real text, name and role when received.
TESTIMONIAL = None  # e.g. {"quote": "...", "name": "...", "role": "...", "org": "Avantgarde Place"}

# ── Google Ads conversion tracking (consent-gated) ──────────────────────
# Empty GOOGLE_ADS_ID = no Google script is ever loaded; the cookie banner
# still works. Fill these from Google Ads > Goals > Conversions > (action) >
# Tag setup > "Use Google tag": the ID is "AW-123456789" and each send_to
# is "AW-123456789/AbCdEfGhIjK" (one conversion action per kind, or reuse one).
GOOGLE_ADS_ID = "AW-18607983646"   # LiftLine Ads account 196-952-0970 (2 Dec 2026)
GOOGLE_ADS_CONVERSIONS = {
    "form": "AW-18607983646/431fCKrLsMMdEJ6Y_ahF",   # "Demo request (form)" (renamed from "Submit lead form" 4 Dec 2026)
    "phone": "AW-18607983646/yUJtCKWpksUdEJ6Y_ahF",  # "Phone number click (website)": click on a tel: link (4 Dec 2026)
    "email": "AW-18607983646/LKsACKipksUdEJ6Y_ahF",  # "Email click (website)": click on a mailto: link (4 Dec 2026)
}
# False (default, UK ICO-friendly "basic" consent mode): gtag.js is loaded only
# AFTER the visitor accepts. True ("advanced" mode): loaded on every page with
# all consent denied, sending cookieless pings until they accept.
# Google forwarding number (website call tracking, Andrew 4 Dec 2026): for visitors
# who came from an ad AND accepted cookies, gtag hands us a forwarding number and
# llSwapPhone() puts it in place of PHONE_DISPLAY in the text and in every tel: link.
# Without consent gtag never loads, so everyone else sees the real number.
GOOGLE_ADS_CALL = {"to": "AW-18607983646/VZa2CIvQj8UdEJ6Y_ahF", "number": "020 7100 2222"}  # "Calls from website" (60 s+, One)
GOOGLE_TAG_BEFORE_CONSENT = False
CONSENT_DAYS = 182  # remember the choice for about 6 months
# IndexNow (Bing, and search engines that share it): key file served at /<key>.txt
INDEXNOW_KEY = "bbc97409ea17f9cc77f72f1620e70807"
# Cloudflare Web Analytics (cookieless page-view stats). Empty = no beacon.
CF_ANALYTICS_TOKEN = "8c70d5efa7494b6aa4f6fd979276fe50"

ORG = {
    "@type": "Organization",
    "@id": f"{SITE}/#org",
    "name": "LiftLine",
    "legalName": "Thinking Fish Ltd",
    "url": f"{SITE}/",
    "logo": f"{SITE}/assets/liftline-logo-dark.png",
    "email": EMAIL,
    "telephone": PHONE_TEL,
    "identifier": {"@type": "PropertyValue", "propertyID": "Companies House number", "value": "03637036"},
    "address": {
        "@type": "PostalAddress",
        "streetAddress": "4.01 The Tea Building, 56 Shoreditch High Street",
        "addressLocality": "London",
        "postalCode": "E1 6JJ",
        "addressCountry": "GB",
    },
    "areaServed": "GB",
    "description": "LiftLine makes connected screens for the lifts of UK residential buildings: a digital information screen, lift advertising and a two-way emergency intercom over the internet, managed from one web console.",
}
WEBSITE = {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": "LiftLine", "inLanguage": "en-GB", "publisher": {"@id": f"{SITE}/#org"}}

# ─────────────────────────────── icons ───────────────────────────────
I = {
    "news": '<path d="M4 4h13v16H4z"/><path d="M17 8h3v10a2 2 0 0 1-2 2"/><path d="M8 8h5M8 12h5M8 16h3"/>',
    "weather": '<path d="M17 17a4 4 0 0 0 0-8 5.5 5.5 0 0 0-10.6-1.4A3.5 3.5 0 0 0 6 17z"/>',
    "train": '<rect x="5" y="3" width="14" height="14" rx="3"/><path d="M5 9h14"/><circle cx="8.5" cy="13" r="1"/><circle cx="15.5" cy="13" r="1"/><path d="M8 17l-2 4M16 17l2 4"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "bus": '<rect x="4" y="3" width="16" height="15" rx="3"/><path d="M4 11h16"/><circle cx="8" cy="15" r="1"/><circle cx="16" cy="15" r="1"/><path d="M7 18v3M17 18v3"/>',
    "bell": '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10 21a2 2 0 0 0 4 0"/>',
    "megaphone": '<path d="M3 11l16-7v16L3 13z"/><path d="M3 11v2a2 2 0 0 0 2 2h2"/><path d="M19 9a3 3 0 0 1 0 6"/>',
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>',
    "music": '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>',
    "button": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/>',
    "console": '<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8M12 17v4"/>',
    "tablet": '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M11 18h2"/>',
    "camera": '<path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="M22 6l-10 7L2 6"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    "speaker": '<path d="M11 5L6 9H2v6h4l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7M19 5a10 10 0 0 1 0 14"/>',
    "users": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>',
    "list": '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
    "calendar": '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    "wifi": '<path d="M2 8.5a16 16 0 0 1 20 0"/><path d="M5 12a11 11 0 0 1 14 0"/><path d="M8.5 15.5a6 6 0 0 1 7 0"/><circle cx="12" cy="19" r="1"/>',
    "image": '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="M21 15l-5-5L5 21"/>',
    "check": '<path d="M20 6L9 17l-5-5"/>',
    "pound": '<path d="M18 7a4 4 0 0 0-7-2.5C10 6 10 8 10 10v4c0 2-1 4-3 5h11M7 12h7"/>',
    "eye-off": '<path d="M17.9 17.9A10 10 0 0 1 12 20c-7 0-11-8-11-8a18.5 18.5 0 0 1 5.1-5.9M9.9 4.2A9 9 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.2 3.2M1 1l22 22"/>',
    "signal": '<path d="M2 20h.01M7 20v-4M12 20v-8M17 20V8M22 4v16"/>',
    "lock": '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    "refresh": '<path d="M23 4v6h-6M1 20v-6h6"/><path d="M3.5 9a9 9 0 0 1 14.8-3.4L23 10M1 14l4.7 4.4A9 9 0 0 0 20.5 15"/>',
    "totem": '<rect x="7" y="2" width="10" height="17" rx="1.5"/><path d="M9 22h6M12 19v3"/>',
    "voice": '<path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2M12 19v4M8 23h8"/>',
}


def icon(name, cls="icon"):
    return f'<div class="{cls}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{I[name]}</svg></div>'


def check_svg():
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{I["check"]}</svg>'


def card(ic, title, body, link=None, red=False):
    more = f'<p><a class="card__link" href="{link[0]}">{link[1]} &rarr;</a></p>' if link else ""
    return f'<div class="card">{icon(ic, "icon icon--red" if red else "icon")}<h3>{title}</h3><p>{body}</p>{more}</div>'


# ─────────────────────────────── FAQ bank ───────────────────────────────
# Answers are written to be quoted on their own (AI answer engines lift a
# single answer out of context), so each one names LiftLine and stands alone.
FAQ = {
    "what": ("What is LiftLine?",
             "LiftLine is a connected screen for the lifts of residential buildings, made by Thinking Fish Ltd in London. A wall-mounted screen in the lift car shows live local information (news, weather, Tube status and departures) and the building's own notices, can carry adverts that earn income for the building, and doubles as a two-way emergency intercom that calls a nominated phone number over the internet. Everything is managed from a web console at app.myliftline.com."),
    "who": ("Who is LiftLine for?",
            "LiftLine is for UK residential building owners and freeholders, managing agents, estate and building managers, and lift maintenance companies. One console handles many estates, so a managing agent can run every building it looks after from one login."),
    "how_call": ("How does the LiftLine emergency intercom work?",
                 "A passenger presses the red emergency button on the LiftLine screen, or the lift's own alarm button if a LiftLine alarm box is fitted. The screen plays a short spoken instruction and asks them to confirm, either by tapping Confirm or by pressing and holding the button for at least five seconds. Once confirmed, the screen places a two-way voice call over the internet to the phone number you nominated (with a backup number if nobody answers) and sends an urgent email to your alert list."),
    "who_answers": ("Who answers a LiftLine emergency call?",
                    "Whoever you choose. Each estate has a main emergency number and an optional backup number: a concierge desk, a managing agent's out-of-hours line, your lift maintenance company or a 24-hour monitoring centre. Any UK mobile or landline number can be used; premium-rate numbers are refused. The person who answers first hears a short announcement naming the building and the lift, then is connected to the passenger."),
    "false": ("How does LiftLine reduce false alarms?",
              "One press does not call anyone. The screen plays a spoken instruction and waits for the passenger to confirm, by tapping Confirm or holding the emergency button for at least five seconds. If nobody confirms within 20 seconds the alert cancels itself automatically and no call is made. Every press is logged with three still photos from the screen's front camera, so repeated misuse can be traced."),
    "internet": ("What happens to the emergency call if the internet is down?",
                 "The LiftLine call travels over the building's internet connection, so without a connection it cannot connect and the alert email cannot be sent. The screen tells the passenger the call did not connect and directs them to the lift's own alarm button."),
    "recorded": ("Are LiftLine emergency calls recorded?",
                 "No. LiftLine does not record emergency calls. It logs that a press happened, whether it was confirmed, and how the call ended. When the emergency button is pressed, the screen's front camera takes three still photos (not video), which are attached to the urgent email and deleted automatically after 90 days."),
    "music": ("Can LiftLine play background music in the lift?",
              "Yes. Each estate can switch on background radio, choose a station from a list of UK radio stations managed centrally by LiftLine, and set the volume, the hours and the days it plays. Individual screens can be switched on or off. The music stops the instant the emergency button is pressed and resumes a few seconds after the emergency ends. Playing radio in communal areas normally requires the building to hold TheMusicLicence from PPL PRS."),
    "music_licence": ("Do I need a music licence to play radio in a lift?",
                      "Usually, yes. Playing radio in communal areas such as lifts and lobbies normally needs the building to hold TheMusicLicence from PPL PRS. LiftLine's music is off by default and the console reminds you to check the licence before switching it on."),
    "alarm_button": ("Can LiftLine connect to the lift's existing alarm button?",
                     "Yes. LiftLine works with your lift's existing alarm button, so passengers can use the button they already know: a press starts the same guided emergency call as the button on the screen. The link is monitored around the clock, so you are told straight away if it ever stops working."),
    "info": ("What information does a LiftLine screen show?",
             "A LiftLine screen rotates through live news headlines with a scrolling news ticker, local weather with a seven-day forecast, the status of London Underground, Overground, Elizabeth line and DLR lines, live departures from the nearest station, bus departures from chosen stops, and the building's own notices. The order of screens is set in the cloud and empty screens are skipped automatically."),
    "outside_london": ("Does LiftLine work outside London?",
                       "Yes for news, weather, notices, adverts, music and the emergency intercom, which work anywhere in the UK with an internet connection. The live transport screens use Transport for London data, so line status and departures are available for buildings served by TfL stations and bus stops; elsewhere those screens are simply left out of the rotation."),
    "notice_speed": ("How quickly does a new notice appear on the screens?",
                     "Within a few minutes. Screens check for new notices and adverts every two minutes, and notices can be scheduled with start and end dates in advance, so they appear and disappear on their own."),
    "notice_target": ("Can I show a notice in only one lift?",
                      "Yes. Each notice and advert can be shown in every lift on the estate or targeted at specific lifts, and each has its own start and end date."),
    "ads_how": ("How do adverts work on LiftLine screens?",
                "Adverts are full-screen images uploaded in the LiftLine console. Each advert has a start date, an optional end date and a choice of lifts. Screens show one advert per rotation, after the information screens and notices, and adverts take turns so no single advertiser takes over. Nothing about residents is tracked or shared with advertisers."),
    "ads_income": ("How does a building earn money from LiftLine adverts?",
                   "There are two ways, and the building chooses. Revenue share: LiftLine sells the advert slots on the building's lift screens and shares the revenue with the building. Or sell it yourself: the building sells the advertising space directly, for example to local cafés, gyms, estate agents and restaurants, and keeps all of the revenue. Either way, adverts are scheduled in the LiftLine console."),
    "ads_tracking": ("Do LiftLine adverts track residents?",
                     "No. LiftLine screens have no advertising trackers and collect no data about the people who travel in the lift. Adverts are images scheduled in the console, the same way notices are."),
    "offline": ("What happens if the screen loses its internet connection?",
                "The screen keeps the last good content and, after three failed attempts in a row, shows a clean \"We will be back soon\" card instead of a broken page. It recovers by itself as soon as the connection returns. LiftLine is alerted when a screen stops reporting in."),
    "install": ("How is LiftLine installed?",
                "A wall-mounted screen is fitted in the lift car with power and an internet connection. We survey the internet connectivity at each building and provide a suitable solution to run the technology. The screen is then paired remotely: it shows a short code, and a manager types that code into the console. Nothing is typed on the screen itself. The alarm box, if used, is connected to the lift's alarm button by your lift contractor."),
    "pairing": ("How do you pair a LiftLine screen to a building?",
                "Switch on the screen and LiftLine shows a six-character code. Sign in to app.myliftline.com, choose Pair a display, type the code and pick the building and lift. The screen picks up its building within seconds and starts showing that estate's content."),
    "hardware": ("What hardware does LiftLine use?",
                 "In the lift car, LiftLine runs on a wall-mounted portrait screen, centrally managed and locked to LiftLine so passengers cannot leave it or change its settings. For lobbies and receptions there is a large portrait digital totem showing the same content. The optional alarm box links the lift's alarm button to the lift screen, and the compact LiftLine Lift Reader reads guest QR codes and PINs in lifts that only need access control."),
    "console": ("What can I do in the LiftLine console?",
                "The console at app.myliftline.com is where you manage organisations, estates, lifts and screens; write notices with pictures; schedule adverts; choose the weather location, nearest station and bus stops; set how long each screen stays up; set up the emergency call, alert emails and music; pair new screens; see which screens are online and any warnings; and read the audit log of emergency presses."),
    "multi": ("Can one company manage many buildings in LiftLine?",
              "Yes. LiftLine is multi-estate and multi-tenant: an organisation such as a managing agent holds many estates, each with its own lifts and screens, and users only see their own organisation's buildings. Users can be organisation admins or estate managers."),
    "va_what": ("What is LiftLine visitor floor access?",
                "Residents use the LiftLine app to create visitor passes: a QR code and a PIN, single use or multi-use, valid for the times they choose. In the lift, the visitor holds the QR code up to the LiftLine screen's camera or types the PIN, and the lift lets them select that resident's floor."),
    "va_delivery": ("Can food delivery riders get to a resident's floor?",
                "Yes. A resident can create a short-term delivery PIN in the app, for example valid for 30 minutes and one trip, and paste it into the note on Uber Eats, Deliveroo or any other delivery app. The rider types it into the lift screen and can reach that floor only."),
    "va_problem": ("Why do residents' guests need a pass for the lift?",
                "In many modern buildings the lift is access-controlled, so it only goes to a floor when a resident presents their fob. That means a resident has to come down to collect each guest, or the concierge has to walk the guest to the lift and present a fob to select the right floor. With LiftLine, residents issue guest passes from the app instead, so guests arrive on their own, seamlessly and without fuss, and the concierge stays free for everyone else."),
    "va_estate": ("Can a guest pass open the building's doors as well as the lift?",
                "In some installations, yes. LiftLine implementations have gone as far as estate-wide access: the same guest pass lets the guest in through the entrance doors, through internal doors and into the lift, straight to the resident's apartment, and the resident gets an in-app and push notification at each point. What is possible depends on the building's existing access control, which we survey first."),
    "va_existing": ("Does it work with lifts that already restrict floors to residents?",
                "Yes. Where a lift already limits floors to residents with fobs, LiftLine adds guest passes alongside it. Where there is no restriction yet, it can be added as part of the installation, wired in by your lift contractor. LiftLine only enables a floor call; it never touches the lift's safety circuits, and fire service and emergency operation work as before."),
    "va_control": ("Can a pass be cancelled, and is there a record?",
                "Residents can cancel a pass at any time in the app, and it stops working at once. Every use is logged, so the estate manager can see in the console which pass was used, in which lift and when."),
    "va_unit": ("Do I need a LiftLine screen in the lift to use visitor access?",
                "No. Visitor access works on the LiftLine screen, or on the LiftLine Lift Reader: a compact wall-mounted reader with a 2.8-inch touch screen and a camera, for lifts that only need access control."),
    "rd_what": ("What is the LiftLine Lift Reader?",
                "The LiftLine Lift Reader is a compact QR code and PIN reader for the lift car, made by LiftLine. It measures 76 x 143 x 38.5 mm and has a 2.8-inch touch screen, a camera with a live picture so guests can line up their QR code, and a status light. A guest scans the QR code from their pass, or types a 6-digit PIN, and the lift enables the one floor that pass allows. It works with the same resident app passes and delivery PINs as the LiftLine screen."),
    "rd_vs_screen": ("Should we choose the Lift Reader or the LiftLine screen?",
                "Choose the LiftLine Lift Reader when the estate only wants access control in the lift: guest passes and delivery PINs, and nothing else. Choose the larger LiftLine screen when you also want live information and notices, advertising income and the two-way emergency intercom, as the screen does visitor access as well. The Lift Reader does not show information or adverts and does not provide the emergency intercom."),
    "rd_install": ("How is the LiftLine Lift Reader installed?",
                "The Lift Reader fixes to a wall plate, on wall plugs or a standard UK single back box, and one network cable powers it and connects it. The cable comes straight out of the wall behind the reader, so nothing runs across the lift wall, and no screws show on the front. Your lift contractor wires the floor enable into the lift controller. We survey the internet connectivity at each building and provide a suitable solution."),
    "rd_finish": ("What finishes does the Lift Reader come in?",
                "Two standard finishes: satin black with a gold logo and accent ring, and warm white with a charcoal face. The LiftLine logo is recessed into the body. Ask us if your building needs something to match its lift interiors."),
    "app_what": ("What does the LiftLine resident app do?",
                "The LiftLine resident app lets approved residents create guest QR passes and delivery PINs for their own floor, share them by iMessage, WhatsApp, email or any messaging app, and see or cancel every pass. Guests can add their pass to Apple Wallet or Google Wallet. The app is available as LiftLine, or as a custom-branded app for your development, such as the Avantgarde Place app."),
    "app_enrol": ("How does the estate control who joins the resident app?",
                "Residents join by scanning the estate's joining QR code, which is normally held by the concierge, so only people who are actually in the building can ask to join. The estate team then approves each resident and sets their floor, and can remove a resident at any time, for example when they move out."),
    "app_share": ("How do guests receive a pass from the resident app?",
                "The resident taps Send and picks iMessage, WhatsApp, email or any other messaging app on their phone. The guest gets a link to the pass with its QR code, valid only for the times the resident chose, and can add it to Apple Wallet or Google Wallet. Delivery PINs are pasted into the note on the delivery app."),
    "app_brand": ("Can the resident app carry our development's own brand?",
                "Yes. The resident app is available as LiftLine, or custom-branded for your development with its own name, logo and colours, and it can carry more than lift access: Avantgarde Place's app, for example, also has the concierge chat, building information, a resident ID and local departures. Pricing available on request."),
    "totem": ("Does LiftLine work on lobby screens as well as in lifts?",
              "Yes. LiftLine runs on large portrait digital totems in lobbies and receptions. It shows the same news, weather, transport, notices and adverts as the lift screens and can play the estate's background music. The standard totem is not a touchscreen and does not have the emergency call, which is designed for the lift car."),
    "cost": ("How much does LiftLine cost?",
             "Pricing available on request. It depends on the number of lifts and which features you use, so book a demo or send an enquiry and we will quote for your building."),
    "switchoff": ("Our lift phone line is being switched off. What are the options?",
                  "BT and Openreach are switching off the old analogue (copper) telephone network, so lift emergency diallers that depend on a landline need a new way to connect. The usual options are: move the existing dialler onto a digital line, fit a mobile-network (GSM or 4G) autodialler with a SIM card, or use an internet-based intercom such as LiftLine. If you choose a mobile autodialler, check the signal inside the lift car and the shaft first, as it is often weak or absent, especially in tall buildings, and remember that the SIM and its contract then have to be maintained, renewed and monitored. LiftLine does not use SIM cards: its two-way intercom uses Voice over IP over the building's internet connection from the screen in the lift, with high-quality audio, and its screens and alarm boxes are monitored 24/7, so a fault is reported to us rather than discovered when someone is trapped."),
    "no_sim": ("Does the LiftLine emergency intercom use a SIM card?",
                "No. LiftLine does not use SIM cards. A SIM in a lift has to be maintained, its contract renewed and its signal monitored, signal inside a lift car and shaft is often weak or absent, and local mobile network problems and outages are outside anyone's control. LiftLine's emergency intercom uses Voice over IP over the building's internet connection instead, for a dependable, always-on connection, high-quality two-way audio, and monitoring 24/7: if a screen or alarm box stops reporting, our team is alerted automatically."),
    "monitored": ("How do you know the LiftLine emergency intercom is working?",
                  "Automated checks run around the clock. Every LiftLine screen reports in regularly; if one stops reporting for 20 minutes (screen off, app closed or no internet connection), our team is alerted automatically, and again when it comes back. A LiftLine alarm box sends a heartbeat every five seconds; if it is lost for a minute, the screen reports it and we are emailed. The console also shows each screen's last contact and warns if its volume is low or its microphone or camera is blocked, which would stop the call working properly."),
    "extras": ("Can LiftLine provide Wi-Fi or CCTV in the lift?",
               "Yes, as optional extras. Alongside the LiftLine screen we can bring Wi-Fi coverage into the lift car and communal areas, and fit an in-lift CCTV camera. Ask for them when you book a demo."),
    "signage": ("Do you provide signage for the emergency button and camera?",
                "Yes. We can provide customised lift signage on request, for example notices explaining how to use the emergency button and that the screen's camera takes photos when the emergency button is pressed."),
    "photos": ("Why does LiftLine take photos when the emergency button is pressed?",
               "So that whoever receives the alert can see what is happening in the lift, and so that false alarms which call out the lift company can be traced. The screen's front camera takes three still photos in the first few seconds after a press. They are attached to the urgent email and deleted automatically after 90 days. LiftLine does not record video. We can provide customised lift signage on request, including a notice that the camera takes photos when the emergency button is pressed."),
    "spoken": ("What does the passenger hear when they press the LiftLine emergency button?",
               "A short spoken instruction tells them to press and hold the button for at least five seconds, or press Confirm on the screen, to call for help. Once they confirm, a second message tells them the call is being made. Any background music stops the moment the button is pressed."),
    "test_mode": ("Can we test the LiftLine emergency call without alarming anyone?",
                  "Yes. An estate can be put into test mode: calls and emails are clearly marked as a test, and the person who answers hears \"TEST CALL\" before being connected."),
}

# ─────────────────────────────── layout ───────────────────────────────
NAV = [
    ("/digital-information-screen", "Information screen"),
    ("/lift-advertising-screens", "Advertising"),
    ("/lift-emergency-intercom", "Emergency intercom"),
    ("/lift-visitor-access", "Visitor access"),
    ("/features", "All features"),
    ("/guides", "Guides"),
    ("/faq", "FAQ"),
]


def header(path):
    links = "".join(
        f'<a href="{h}"{" aria-current=\"page\"" if path == h or (h == "/features" and path.startswith("/features")) else ""}>{t}</a>'
        for h, t in NAV)
    mlinks = "".join(f'<a href="{h}">{t}</a>' for h, t in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap site-header__in">
    <a class="brand" href="/" aria-label="LiftLine home"><img src="/assets/liftline-logo-dark.png" alt="LiftLine" width="580" height="180"></a>
    <nav class="nav" aria-label="Main">{links}
      <span class="nav__cta"><a class="btn btn--ghost btn--sm" href="{CONSOLE}" rel="noopener">Sign in</a><a class="btn btn--primary btn--sm" href="/contact" data-enquiry>Book a demo</a></span>
    </nav>
    <details class="menu"><summary aria-label="Open menu">Menu</summary>
      <div class="menu__panel">{mlinks}<a href="/contact">Contact</a><a href="{CONSOLE}" rel="noopener">Sign in to the console</a><a class="btn btn--primary" href="/contact" data-enquiry>Book a demo</a></div>
    </details>
  </div>
</header>'''


FOOTER = f'''<footer class="site-footer">
  <div class="wrap">
    <div class="footer__grid">
      <div class="footer__brand">
        <img src="/assets/liftline-logo.png" alt="LiftLine" width="580" height="180" decoding="async">
        <p style="margin-top:14px">Connected screens for the lifts of UK residential buildings: information, advertising income and a two-way emergency intercom.</p>
        <p><a href="mailto:{EMAIL}">{EMAIL}</a><br><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></p>
      </div>
      <div><h2>Product</h2><ul>
        <li><a href="/digital-information-screen">Digital information screen</a></li>
        <li><a href="/lift-advertising-screens">Lift advertising</a></li>
        <li><a href="/lift-emergency-intercom">Emergency intercom</a></li>
        <li><a href="/lift-visitor-access">Visitor floor access</a></li>
        <li><a href="/lift-qr-reader">Lift Reader (QR and PIN)</a></li>
        <li><a href="/resident-app">Resident app</a></li>
        <li><a href="/features">All features</a></li>
      </ul></div>
      <div><h2>Features</h2><ul>
        <li><a href="/features/notices">Building notices</a></li>
        <li><a href="/features/music">Background music</a></li>
        <li><a href="/features/alarm-button">Lift alarm button link</a></li>
        <li><a href="/features/console">Management console</a></li>
        <li><a href="/features/hardware">Screens and hardware</a></li>
      </ul></div>
      <div><h2>Company</h2><ul>
        <li><a href="/contact">Contact</a></li>
        <li><a href="/guides">Guides</a></li>
        <li><a href="/faq">FAQ</a></li>
        <li><a href="/support">Support</a></li>
        <li><a href="/privacy">Privacy</a></li>
        <li><a href="{CONSOLE}" rel="noopener">Console sign-in</a></li>
        <li><button type="button" class="linkbtn" data-cookie-settings>Cookie settings</button></li>
      </ul></div>
    </div>
    <div class="footer__legal">&copy; 2026 LiftLine is a trading name of Thinking Fish Ltd, registered in England &amp; Wales, company number 03637036. Registered office: 4.01 The Tea Building, 56 Shoreditch High Street, London E1 6JJ. Screen images are illustrations.</div>
  </div>
</footer>'''


def enquiry_form(id_prefix, topic=""):
    opts = ["", "Digital information screen", "Advertising income", "Emergency intercom", "Visitor access", "Lift Reader", "Resident app", "Background music", "Alarm button link", "Everything"]
    o = "".join(f'<option value="{x}"{" selected" if x == topic else ""}>{x or "Choose one (optional)"}</option>' for x in opts)
    return f'''<form class="form" data-enquiry-form novalidate>
  <div class="form__row">
    <label class="field"><span>Name</span><input name="name" type="text" autocomplete="name" required maxlength="80"></label>
    <label class="field"><span>Email</span><input name="email" type="email" autocomplete="email" required maxlength="254"></label>
  </div>
  <div class="form__row">
    <label class="field"><span>Phone (optional)</span><input name="phone" type="tel" autocomplete="tel" maxlength="40"></label>
    <label class="field"><span>Building or company (optional)</span><input name="building" type="text" autocomplete="organization" maxlength="120"></label>
  </div>
  <label class="field"><span>Most interested in</span><select name="interest">{o}</select></label>
  <label class="field"><span>Anything we should know?</span><textarea name="details" rows="4" maxlength="1800" placeholder="How many buildings and lifts, and what you would like the screens to do."></textarea></label>
  <button class="btn btn--primary" type="submit">Send enquiry</button>
  <p class="form__note">We use your details only to reply to your enquiry. See our <a href="/privacy">privacy notice</a>.</p>
</form>
<div class="form__ok" data-ok hidden role="status">{icon("check")}<h3>Thank you, your enquiry has arrived.</h3><p>We will be in touch shortly to arrange a demo.</p></div>'''


ADS_CFG = json.dumps({"id": GOOGLE_ADS_ID, "conv": GOOGLE_ADS_CONVERSIONS, "call": GOOGLE_ADS_CALL, "early": GOOGLE_TAG_BEFORE_CONSENT, "days": CONSENT_DAYS})

# Runs in <head> BEFORE any tag: Consent Mode v2 defaults to everything denied,
# then re-applies a stored choice so a returning visitor who accepted is
# measured from the first page view. Kept tiny and inline on purpose.
CONSENT_HEAD = '<script>' + (
    "window.LL_ADS=" + ADS_CFG + ";"
    "window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
    "gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied',wait_for_update:500});"
    "gtag('set','ads_data_redaction',true);"
    "(function(){var c=null;try{var r=JSON.parse(localStorage.getItem('ll_consent')||'null');"
    "if(r&&r.t&&Date.now()-r.t<LL_ADS.days*864e5)c=r.v;}catch(e){}"
    "window.LL_CONSENT=c;"
    "if(c==='granted'){gtag('consent','update',{ad_storage:'granted',ad_user_data:'granted',ad_personalization:'granted',analytics_storage:'granted'});gtag('set','ads_data_redaction',false);}"
    "window.llLoadGtag=function(){var A=window.LL_ADS;if(!A.id||window.llGtagLoaded)return;window.llGtagLoaded=1;"
    "var s=document.createElement('script');s.async=1;s.src='https://www.googletagmanager.com/gtag/js?id='+encodeURIComponent(A.id);"
    "document.head.appendChild(s);gtag('js',new Date());gtag('config',A.id);"
    "if(A.call&&A.call.to)gtag('config',A.call.to,{phone_conversion_number:A.call.number,phone_conversion_callback:function(f,m){llSwapPhone(f,m);}});};"
    # Swap the shown number and tel: links for the Google forwarding number (runs once the DOM is ready).
    "window.llSwapPhone=function(f,m){var A=window.LL_ADS,from=A.call.number;if(!f)return;var tel='tel:'+String(m||f).replace(/[^0-9+]/g,'');"
    "var go=function(){var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),n,l=[];while(n=w.nextNode())if(n.nodeValue.indexOf(from)>-1)l.push(n);"
    "l.forEach(function(n){n.nodeValue=n.nodeValue.split(from).join(f);});"
    "document.querySelectorAll('a[href^=\"tel:\"]').forEach(function(a){a.setAttribute('href',tel);});window.LL_GFN=f;};"
    "if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',go);else go();};"
    "if(LL_ADS.id&&(c==='granted'||LL_ADS.early))llLoadGtag();})();"
) + '</script>'

# Cloudflare Web Analytics: cookieless, so not gated by the consent banner (Andrew approved 29 Nov)
CF_BEACON = (f'<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{{"token": "{CF_ANALYTICS_TOKEN}"}}\'></script>'
             if CF_ANALYTICS_TOKEN else "")

COOKIE_BANNER = '''<div class="cookie" id="cookie" role="region" aria-labelledby="cookie-title" aria-describedby="cookie-text" hidden>
  <p class="cookie__title" id="cookie-title">Cookies</p>
  <p class="cookie__text" id="cookie-text">We would like to use cookies to measure whether our Google adverts bring people to this site. Nothing is set unless you accept. <a href="/privacy#cookies">Privacy notice</a></p>
  <div class="cookie__btns"><button type="button" class="cookie__btn" data-consent="denied">Reject</button><button type="button" class="cookie__btn" data-consent="granted">Accept</button></div>
</div>'''

MODAL = f'''<div class="modal" id="enquiry" hidden>
  <div class="modal__overlay" data-close></div>
  <div class="modal__dialog" role="dialog" aria-modal="true" aria-labelledby="enq-title">
    <button class="modal__x" type="button" data-close aria-label="Close">&times;</button>
    <p class="eyebrow">Book a demo</p>
    <h2 id="enq-title">Bring LiftLine to your building</h2>
    <p class="muted">Tell us a little about your building and we will arrange a 20-minute demo.</p>
    {enquiry_form("m")}
  </div>
</div>'''


def breadcrumbs(trail):
    """trail: list of (path, name); last is the current page."""
    items = []
    for i, (p, n) in enumerate(trail):
        if i == len(trail) - 1:
            items.append(f'<li aria-current="page">{n}</li>')
        else:
            items.append(f'<li><a href="{p}">{n}</a></li>')
    html_ = f'<nav class="crumbs wrap" aria-label="Breadcrumb"><ol>{"".join(items)}</ol></nav>'
    ld = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": html.unescape(n), "item": SITE + (p if p != "/" else "/")}
        for i, (p, n) in enumerate(trail)]}
    return html_, ld


def faq_block(keys, heading="Frequently asked questions", intro=None):
    items = "".join(
        f'<details><summary>{FAQ[k][0]}</summary><div class="faq__a"><p>{FAQ[k][1]}</p></div></details>' for k in keys)
    ld = {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": FAQ[k][0], "acceptedAnswer": {"@type": "Answer", "text": FAQ[k][1]}} for k in keys]}
    intro_html = f'<p class="lede">{intro}</p>' if intro else ""
    return f'''<section class="section" id="faq"><div class="wrap narrow">
  <h2>{heading}</h2>{intro_html}
  <div class="faq">{items}</div>
</div></section>''', ld


def cta(title="See LiftLine in your building", body="Book a 20-minute demo. We will show you the live screens, the console and the emergency call, and talk through installation for your lifts.", topic=""):
    t = f' data-topic="{topic}"' if topic else ""
    return f'''<section class="section section--tight"><div class="wrap">
  <div class="cta"><h2>{title}</h2><p>{body}</p>
    <div class="btn-row"><a class="btn btn--light" href="/contact" data-enquiry{t}>Book a demo</a><a class="btn btn--onnavy" href="mailto:{EMAIL}">{EMAIL}</a></div>
  </div>
</div></section>'''


def page(path, title, desc, body, ld=None, og_image="og-default.jpg", out=None, og_type="website", noindex=False):
    canonical = SITE + path
    graph = [ORG, WEBSITE] + (ld or [])
    ldjson = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)
    robots = '<meta name="robots" content="noindex">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">'
    doc = f'''<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canonical}">
{robots}
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<meta name="theme-color" content="#0A1929">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="LiftLine">
<meta property="og:locale" content="en_GB">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/assets/og/{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="{SITE}/assets/og/{og_image}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Geist+Mono:wght@500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/site.css">
{CONSENT_HEAD}
<script type="application/ld+json">
{ldjson}
</script>
</head>
<body>
{header(path)}
<main id="main">
{body}
</main>
{FOOTER}
{MODAL}
{COOKIE_BANNER}
<script src="/site.js" defer></script>
{CF_BEACON}
</body>
</html>
'''
    target = PUB / (out or (path.strip("/") + ".html" if path != "/" else "index.html"))
    target.parent.mkdir(parents=True, exist_ok=True)
    if not SHOW_PHOTO_PLACEHOLDERS:
        # Hidden photo slots leave empty grids (and one empty section) behind; drop them so no blank gaps show.
        doc = re.sub(r'<section class="section section--tight"><div class="wrap"><div class="grid grid--[23]"[^>]*></div></div></section>', "", doc)
        doc = re.sub(r'<div class="grid grid--[23]"[^>]*></div>', "", doc)
    target.write_text(doc)
    return path


def service_ld(path, name, desc, stype):
    return {"@type": "Service", "@id": f"{SITE}{path}#service", "name": name, "serviceType": stype,
            "description": desc, "provider": {"@id": f"{SITE}/#org"}, "areaServed": {"@type": "Country", "name": "United Kingdom"},
            "url": SITE + path, "isRelatedTo": {"@id": f"{SITE}/#product"}}


PRODUCT_LD = {
    "@type": ["Product", "SoftwareApplication"],
    "@id": f"{SITE}/#product",
    "name": "LiftLine",
    "url": f"{SITE}/",
    "image": f"{SITE}/assets/og/og-default.jpg",
    "brand": {"@id": f"{SITE}/#org"},
    "manufacturer": {"@id": f"{SITE}/#org"},
    "category": "Lift digital signage and emergency communication",
    "applicationCategory": "BusinessApplication",
    "operatingSystem": "Supplied LiftLine screens; web console in any modern browser",
    "description": "LiftLine is a connected screen for the lifts of residential buildings: a digital information screen (news, weather, TfL status and departures, building notices), full-screen advertising that earns income for the building, and a two-way emergency intercom over the internet with spoken guidance, false-alarm protection, press photos and urgent email alerts. Optional background radio and a link to the lift's own alarm button. Managed from a multi-estate web console.",
    "featureList": [
        "Two-way emergency intercom using Voice over IP to a nominated phone number, with backup number; no SIM cards, phone line or GSM signal needed",
        "Around-the-clock monitoring: alerts when a screen stops reporting or an alarm box goes offline",
        "Spoken guidance and false-alarm protection: confirm by tapping Confirm or holding the button for 5 seconds; unconfirmed presses cancel after 20 seconds",
        "Three still photos from the front camera on every emergency press, attached to an urgent email",
        "LiftLine alarm box: links the lift's own alarm button to the screen; hold 5 seconds to call",
        "Live news headlines and scrolling news ticker",
        "Local weather with seven-day forecast",
        "London Underground, Overground, Elizabeth line and DLR line status",
        "Live train and bus departures from nearby TfL stations and stops",
        "Building notices with pictures, categories, schedules and per-lift targeting",
        "Full-screen adverts scheduled per lift; revenue share with LiftLine or the building sells the space and keeps all revenue",
        "Optional extras: lift Wi-Fi, in-lift CCTV and customised lift signage",
        "Background radio per estate with hours, days and volume, stopping instantly in an emergency",
        "Screen order and timing controlled from the cloud",
        "Multi-estate web console with organisations, roles and audit log",
        "Remote pairing by code; centrally managed screens locked to LiftLine",
        "Offline card and automatic recovery; alerts when a screen goes offline",
        "Large portrait lobby totems",
    ],
}

# ─────────────────────────────── illustrations ───────────────────────────────
EC_CONFIRM = '''<div class="device"><div class="ec" role="img" aria-label="Illustration of the LiftLine emergency confirm screen: Are you trapped in the lift? Confirm or Cancel, cancelling automatically in 20 seconds">
  <div class="ec__tag">EMERGENCY BUTTON PRESSED</div>
  <div><div class="ec__q">Are you trapped in the lift?</div>
  <p class="ec__p">Press and hold the emergency button for at least five seconds, until the emergency call is activated. Or press Confirm on the screen.</p>
  <div class="ec__confirm"><b>Confirm</b><span>Call for emergency assistance</span></div></div>
  <div><div class="ec__cancel">Cancel</div><div class="ec__count">Cancelling automatically in <b>18s</b></div></div>
</div></div>'''

EC_MINI = '''<div class="device" style="padding:8px;border-radius:18px"><div class="ec" role="img" aria-label="Illustration of the LiftLine emergency confirm screen">
  <div class="ec__tag">EMERGENCY BUTTON PRESSED</div>
  <div class="ec__q" style="font-size:11cqw">Are you trapped in the lift?</div>
  <div class="ec__confirm"><b>Confirm</b><span>Call for emergency assistance</span></div>
  <div><div class="ec__cancel">Cancel</div><div class="ec__count">Cancelling automatically in <b>18s</b></div></div>
</div></div>'''

EC_CALL = f'''<div class="device"><div class="ec ec--call" role="img" aria-label="Illustration of the LiftLine screen during a connected emergency call">
  <div class="ec__pulse"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{I["phone"]}</svg></div>
  <div class="ec__tag">CALL TIME</div>
  <div class="ec__timer">01:24</div>
  <div class="ec__q">Connected, speak now</div>
  <p class="ec__p">You're speaking to the concierge. Help is on its way. Speak towards this screen.</p>
  <div class="ec__hang">Hang up</div>
</div></div>'''

ADMOCK = '''<div class="admock"><div class="admock__screen" role="img" aria-label="Illustration of a full-screen local advert on a LiftLine lift screen, with a QR code offer">
  <span class="admock__tag">ADVERT · FULL SCREEN</span>
  <div class="admock__brand">TANNER STREET COFFEE</div>
  <div class="admock__head">A flat white, three minutes away.</div>
  <div class="admock__sub">Roasted round the corner. Open from 06:30 on weekdays.</div>
  <div class="admock__qr"><i></i><span>Scan for 10% off your first coffee</span></div>
</div></div>'''

RADIO = f'''<div class="radio" role="img" aria-label="Illustration of the background music settings for an estate">
  <div class="radio__now"><div class="radio__art"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{I["music"]}</svg></div>
  <div><div class="radio__t">Classical radio</div><div class="radio__s">Playing in 4 lifts · Riverside Court</div></div>
  <div class="radio__bars" aria-hidden="true"><i></i><i></i><i></i><i></i></div></div>
  <div class="radio__rows">
    <div><span>Volume</span><b>40%</b></div>
    <div><span>Hours</span><b>07:00 – 22:00</b></div>
    <div><span>Days</span><b>Every day</b></div>
    <div><span>Lift B</span><b>Off for this screen</b></div>
  </div>
  <div class="radio__stop">Emergency button pressed: music stops at once and resumes a few seconds after the emergency ends.</div>
</div>'''


def console_mock(rows, url="app.myliftline.com/devices"):
    r = "".join(f'<div class="mrow"><div><b>{a}</b><small>{b}</small></div>{c}</div>' for a, b, c in rows)
    return f'<div class="mock" role="img" aria-label="Illustration of the LiftLine web console"><div class="mock__bar"><span class="mock__dot"></span><span class="mock__dot"></span><span class="mock__dot"></span><span class="mock__url">{url}</span></div><div class="mock__body">{r}</div></div>'


def photo_slot(what, ratio="4 / 3"):
    """Dashed placeholder where a real photo will go (Andrew to supply)."""
    if not SHOW_PHOTO_PLACEHOLDERS:
        return ""
    return (f'<figure class="slot" style="aspect-ratio:{ratio}" data-photo-slot>'
            f'<span class="slot__tag">PHOTO PLACEHOLDER</span><span>{what}</span></figure>')


TOTEM_IMG = ('<figure class="totem-fig"><img src="/assets/totem-reception.webp" srcset="/assets/totem-reception-800.webp 800w, /assets/totem-reception.webp 1536w" '
             'sizes="(max-width: 900px) 100vw, 560px" width="1536" height="1024" loading="lazy" '
             'alt="Illustration of a freestanding LiftLine totem screen in a residential building reception, showing local news and weather">'
             '<figcaption>Illustration</figcaption></figure>')


def totem_section(paper=False):
    return f'''<section class="section{' section--paper' if paper else ''}" id="totem"><div class="wrap">
  <div class="split">
    <div>
      <p class="eyebrow">For receptions and lobbies</p>
      <h2>A standalone totem screen for your reception</h2>
      <p>Alongside the lift screens, LiftLine comes as a freestanding portrait totem, ideal for the reception or lobby of a residential or office building. It works on its own, so you can have one in reception without screens in the lifts, or run both together.</p>
      <ul class="checks">
        <li><strong>The same content as the lift screens:</strong> local news, weather, Tube status and live departures, the building's notices and adverts.</li>
        <li><strong>Managed from the same console:</strong> update notices and adverts for the totem and the lifts in one place, and pair it remotely by code.</li>
        <li><strong>Background music</strong> for the lobby, with the same station, volume and hours controls.</li>
        <li><strong>Large portrait screen</strong> (for example 43 or 55 inch) on a slim freestanding stand, so no wall fixing is needed.</li>
      </ul>
      <div class="btn-row"><a class="btn btn--primary" href="/contact" data-enquiry data-topic="Lobby totem">Ask about a reception totem</a><a class="btn btn--ghost" href="/features/hardware">Screens and hardware</a></div>
    </div>
    {TOTEM_IMG}
  </div>
</div></section>'''


def testimonial_block():
    if not TESTIMONIAL:
        return ""  # hidden until Avantgarde Place's real words arrive
    t = TESTIMONIAL
    return (f'<section class="section section--tight"><div class="wrap narrow"><figure class="quote">'
            f'<blockquote><p>&ldquo;{html.escape(t["quote"])}&rdquo;</p></blockquote>'
            f'<figcaption><b>{html.escape(t["name"])}</b>, {html.escape(t["role"])}, {html.escape(t["org"])}</figcaption>'
            f'</figure></div></section>')


def shot(name, alt):
    return f'<img src="/assets/screens/screen-{name}.webp" alt="{alt}" width="600" height="800" loading="lazy" decoding="async">'


def device(name, alt, eager=False):
    img = shot(name, alt)
    if eager:
        img = img.replace('loading="lazy"', 'fetchpriority="high"')
    return f'<div class="device">{img}</div>'


def trust(items):
    return '<div class="trust">' + "".join(f"<span>{check_svg()}{t}</span>" for t in items) + "</div>"


def write(rel, text):
    p = PUB / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


pages = []  # (path, priority, changefreq)

# ═══════════════════════════════ HOME ═══════════════════════════════

VISITOR_HOME = f'''<section class="section" id="visitor-access"><div class="wrap">
  <div class="split split--rev">
    <div>
      <p class="eyebrow">New · Guest passes</p>
      <h2>Guests straight to the right floor, without anyone coming down</h2>
      <p>In access-controlled lifts, residents usually have to come down to collect guests, or the concierge walks them to the lift and presents a fob. With LiftLine, residents issue guest passes from the app: the guest scans a QR code or types a PIN in the lift and goes straight up. In some installations the same pass opens the entrance and internal doors too, and the resident is notified at each point. Short-term delivery PINs mean riders no longer get stuck in the lobby.</p>
      <div class="btn-row"><a class="btn btn--primary" href="/lift-visitor-access">Visitor access</a><a class="btn btn--ghost" href="/contact" data-enquiry data-topic="Visitor access">Ask about it</a></div>
    </div>
    <figure class="totem-fig"><img src="/assets/access/lift-scan.webp" srcset="/assets/access/lift-scan-800.webp 800w, /assets/access/lift-scan.webp 1536w" sizes="(max-width: 900px) 100vw, 560px" width="1536" height="1024" loading="lazy" alt="Illustration: a visitor scanning a QR code on the LiftLine screen in a lift"><figcaption>Illustration</figcaption></figure>
  </div>
</div></section>'''

# ── Lift Reader + resident app (Andrew, 7 Dec 2026) ──
def reader_img(name, alt, cap="", eager=False):
    """CAD product render of the LiftLine Lift Reader (public/assets/reader/: 4:3 at 1536 + 800, or *-sq square at 1000 + 600)."""
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    fc = f"<figcaption>{cap}</figcaption>" if cap else ""
    big, small, w, h = (1000, 600, 1000, 1000) if name.endswith("-sq") else (1536, 800, 1536, 1152)
    return (f'<figure class="totem-fig"><img src="/assets/reader/{name}.webp" srcset="/assets/reader/{name}-800.webp {small}w, /assets/reader/{name}.webp {big}w" '
            f'sizes="(max-width: 900px) 100vw, 560px" width="{w}" height="{h}" {load} decoding="async" alt="{alt}">{fc}</figure>')


def app_shot(name, alt, cap=""):
    """Avantgarde Place app screenshot (approved App Store shots, demo resident only) in a phone frame."""
    fc = f"<figcaption>{cap}</figcaption>" if cap else ""
    return f'<figure class="phone-fig phone-fig--app"><img src="/assets/app/ag-{name}.webp" width="600" height="1304" loading="lazy" decoding="async" alt="{alt}">{fc}</figure>'


def mock_phone(name, alt, cap=""):
    fc = f"<figcaption>{cap}</figcaption>" if cap else ""
    return f'<figure class="phone-fig phone-fig--app"><img src="/assets/access/{name}.webp" width="780" height="1688" loading="lazy" decoding="async" alt="{alt}">{fc}</figure>'


READER_HOME = f'''<section class="section section--paper" id="lift-reader"><div class="wrap">
  <div class="split">
    <div>
      <p class="eyebrow">LiftLine Lift Reader</p>
      <h2>Just want access control in the lift? Fit the Lift Reader</h2>
      <p>A compact QR code and PIN reader for the lift car, for estates that want visitor access without a full information screen. Guests scan the QR code from their pass, or type a 6-digit PIN, and the lift enables the floor that pass allows.</p>
      <ul class="checks">
        <li><strong>Small and neat:</strong> 76 x 143 mm, with a 2.8-inch touch screen, a live camera picture and a status light.</li>
        <li><strong>One cable, hidden:</strong> it is powered and connected by a single network cable that comes straight out of the wall behind it.</li>
        <li><strong>Same passes:</strong> works with the resident app&rsquo;s guest passes and delivery PINs, with every use logged.</li>
      </ul>
      <div class="btn-row"><a class="btn btn--primary" href="/lift-qr-reader">The Lift Reader</a><a class="btn btn--ghost" href="/contact" data-enquiry data-topic="Lift Reader">Ask about it</a></div>
    </div>
    {reader_img("reader-black-sq", "The LiftLine Lift Reader in satin black and gold, mounted on a lift wall, showing a live camera picture of a guest QR code")}
  </div>
</div></section>'''

APP_HOME = f'''<section class="section" id="resident-app"><div class="wrap">
  <div class="split split--rev">
    <div>
      <p class="eyebrow">The LiftLine resident app</p>
      <h2>A resident app for your estate, as LiftLine or in your own brand</h2>
      <p>Residents join by scanning a QR code held by the concierge, and the estate approves each one. Once approved, they create guest QR passes and delivery PINs, send them by iMessage, WhatsApp or email, and guests can add them to Apple Wallet or Google Wallet.</p>
      <div class="btn-row"><a class="btn btn--primary" href="/resident-app">The LiftLine resident app</a><a class="btn btn--ghost" href="/contact" data-enquiry data-topic="Resident app">Ask about it</a></div>
    </div>
    <div class="phones phones--pair">{app_shot("home", "Avantgarde Place app home screen: lift access with guest and delivery codes, resident ID, concierge and emergency information")}{app_shot("guest-pass", "Avantgarde Place app: a guest code with QR code, Add to Apple Wallet and Send to your guest")}</div>
  </div>
  <p class="fig-note">Shown: Avantgarde Place, a custom-branded estate app. Demo account.</p>
</div></section>'''
faq_html, faq_ld = faq_block(["what", "who", "how_call", "switchoff", "info", "ads_income", "music", "install", "extras", "cost"])
PHOTO_STRIP = "" if not SHOW_PHOTO_PLACEHOLDERS else f'''<section class="section section--tight"><div class="wrap">
  <div class="section__head"><p class="eyebrow">In real buildings</p><h2>LiftLine in the lift car</h2></div>
  <div class="grid grid--3">{photo_slot("A LiftLine screen installed in a lift car")}{photo_slot("Residents reading the screen in the lift")}{photo_slot("Lobby totem in a building reception")}</div>
</div></section>'''
home = f'''
<section class="hero"><div class="wrap hero__grid">
  <div>
    <p class="eyebrow">Connected lift screens for UK residential buildings</p>
    <h1>One screen in the lift. Live information, <span class="grad-text">advertising income</span> and a way to call for help.</h1>
    <p class="hero__sub">LiftLine puts a wall-mounted screen in every lift car. Residents get live local information and the building's notices; the building gets advertising space it can earn from; and passengers get a two-way emergency intercom that works over the internet.</p>
    <div class="btn-row"><a class="btn btn--primary" href="/contact" data-enquiry>Book a demo</a><a class="btn btn--ghost" href="#pillars">See what it does</a></div>
    {trust(["Managed from one web console", "Many estates, one login", "Updates without a site visit"])}
  </div>
  <div class="hero__media"><img src="/assets/lift-hero.webp" srcset="/assets/lift-hero-800.webp 800w, /assets/lift-hero.webp 1200w" sizes="(max-width: 900px) 100vw, 560px" width="1200" height="800" alt="Residents in a lift reading a wall-mounted LiftLine screen showing Tube line status" fetchpriority="high"></div>
</div></section>

<section class="section section--paper" id="pillars"><div class="wrap">
  <div class="section__head"><p class="eyebrow">Three jobs, one screen</p><h2>What LiftLine does for your building</h2>
  <p class="lede">Each LiftLine screen does three things at once. Use all three, or start with the one your building needs most.</p></div>
  <div class="pillars">
    <a class="pillar" href="/digital-information-screen"><div class="pillar__media">{shot("tube", "LiftLine screen showing Tube line status, disruptions first")}</div>
      <div class="pillar__body"><div class="pillar__num">01 · INFORMATION</div><h3>Digital information screen</h3><p>News, weather, Tube status and live departures, with the estate manager's notices in between. Residents glance; nobody downloads anything.</p><span class="pillar__more">Information screens &rarr;</span></div></a>
    <a class="pillar" href="/lift-advertising-screens"><div class="pillar__media" style="background:var(--navy-2);padding:18px">{ADMOCK.replace('class="admock"', 'class="admock" style="box-shadow:none;padding:0;max-width:220px"')}</div>
      <div class="pillar__body"><div class="pillar__num">02 · INCOME</div><h3>Advertising revenue for the building</h3><p>Full-screen adverts turn lift journeys into income. Let LiftLine sell the slots and share the revenue, or sell the space yourself and keep it all.</p><span class="pillar__more">Lift advertising &rarr;</span></div></a>
    <a class="pillar" href="/lift-emergency-intercom"><div class="pillar__media" style="background:#1a0b0b;padding:18px"><div style="width:220px">{EC_MINI}</div></div>
      <div class="pillar__body"><div class="pillar__num">03 · SAFETY</div><h3>Two-way emergency intercom</h3><p>Press, confirm, and the screen calls your chosen number using Voice over IP: no SIM cards, no phone line and no mobile signal needed, and monitored around the clock. Urgent email with photos, spoken guidance and false-alarm protection.</p><span class="pillar__more">Emergency intercom &rarr;</span></div></a>
  </div>
</div></section>

<section class="section"><div class="wrap">
  <div class="section__head"><p class="eyebrow">Also included</p><h2>Everything else a lift screen should do</h2></div>
  <div class="grid grid--3">
    {card("music", "Background music", "A radio station per estate, chosen centrally, with volume, hours and days. It stops the instant the emergency button is pressed.", ("/features/music", "Background music"))}
    {card("button", "Lift alarm button link", "The LiftLine alarm box connects the lift's own alarm button to the screen. Press to start the emergency flow; hold for five seconds to call.", ("/features/alarm-button", "Alarm button link"))}
    {card("bell", "Building notices", "Notices with pictures, categories and schedules, shown in every lift or just the ones you pick. Important notices appear in red.", ("/features/notices", "Building notices"))}
    {card("console", "Multi-estate console", "Organisations, estates, lifts and screens in one web console, with roles, device health and an audit log of emergency presses.", ("/features/console", "The console"))}
    {card("tablet", "Managed kiosk screens", "Wall-mounted screens locked to LiftLine, paired remotely by code. Large portrait totems show the same content in the lobby.", ("/features/hardware", "Screens and hardware"))}
    {card("refresh", "Controlled from the cloud", "Screen order, timings, stations and settings are changed centrally and reach every screen within minutes, without an app update or a visit.", ("/features", "All features"))}
  </div>
  <div class="callout" style="margin-top:28px"><strong>Optional extras: lift Wi-Fi and CCTV</strong><p>Add Wi-Fi coverage in the lift car and communal areas, and an in-lift CCTV camera, as part of your LiftLine installation. We can also supply customised lift signage, such as emergency-button and camera notices.</p></div>
</div></section>

{VISITOR_HOME}
{READER_HOME}
{APP_HOME}
{totem_section(paper=True)}
{PHOTO_STRIP}
{testimonial_block()}
<section class="section section--navy"><div class="wrap">
  <div class="section__head"><p class="eyebrow">How it works</p><h2>From survey to live screens</h2></div>
  <div class="steps" style="--n:4">
    <div class="step"><h3>We fit the screen</h3><p>A wall-mounted screen goes in each lift car, with power and an internet connection. We survey the building's connectivity and provide a suitable solution. Optional alarm box wired to the lift's alarm button by your lift contractor.</p></div>
    <div class="step"><h3>Pair it remotely</h3><p>The screen shows a code; a manager types it into the console. Nothing is typed in the lift.</p></div>
    <div class="step"><h3>Set up the estate</h3><p>Weather location, nearest station, bus stops, notices, adverts, emergency numbers and music, all in the console.</p></div>
    <div class="step"><h3>It runs itself</h3><p>Content refreshes automatically, screens recover from dropped connections, and we are alerted if one goes offline.</p></div>
  </div>
</div></section>

<section class="section section--paper"><div class="wrap">
  <div class="section__head"><p class="eyebrow">Who it is for</p><h2>Built for the people who run residential buildings</h2></div>
  <div class="grid grid--4">
    <div class="card"><h3>Building owners</h3><p>A better resident experience in every lift, advertising space the building can earn from, and an extra way to call for help.</p></div>
    <div class="card"><h3>Managing agents</h3><p>Every estate you manage in one console, with each client's buildings kept separate and their own managers given access.</p></div>
    <div class="card"><h3>Estate managers</h3><p>Post a notice from your desk and see it in the lifts within minutes. No more paper notices taped to the wall.</p></div>
    <div class="card"><h3>Lift maintenance companies</h3><p>Emergency calls straight to your line, photos with every press to trace false alarms, and alarm box health monitoring.</p></div>
  </div>
</div></section>
{faq_html}
{cta()}
'''
pages.append((page("/", "LiftLine: lift screens, advertising and emergency intercom",
                   "LiftLine puts a connected screen in your building's lifts: live local information and notices, advertising income for the building, and a two-way emergency intercom over the internet.",
                   home, [PRODUCT_LD, faq_ld]), "1.0", "weekly"))

# ═══════════════════════════════ PILLAR 1: INFORMATION ═══════════════════════════════
P = "/digital-information-screen"
bc_html, bc_ld = breadcrumbs([("/", "Home"), (P, "Digital information screen")])
faq_html, faq_ld = faq_block(["info", "notice_speed", "notice_target", "outside_london", "offline", "totem"])
body = f'''{bc_html}
<section class="hero hero--pillar"><div class="wrap hero__grid">
  <div>
    <p class="eyebrow">Pillar 01 · Digital information screen</p>
    <h1>A digital information screen for every lift in your building</h1>
    <p class="hero__sub">LiftLine turns the lift into the most-read noticeboard in the building: live news, weather, Tube status and departures, with the estate manager's notices in between. Everything updates itself from the cloud.</p>
    <div class="btn-row"><a class="btn btn--primary" href="/contact" data-enquiry data-topic="Digital information screen">Book a demo</a><a class="btn btn--ghost" href="#screens">See the screens</a></div>
    {trust(["No app for residents", "Notices live within minutes", "Portrait screen in the lift car"])}
  </div>
  <div class="hero__media">{device("weather", "LiftLine weather screen: current temperature, conditions and a seven-day forecast", eager=True)}</div>
</div></section>

<section class="section section--paper"><div class="wrap">
  <div class="section__head"><p class="eyebrow">Benefits</p><h2>Why put information in the lift?</h2><p class="lede">Everyone rides the lift, every day, for half a minute with nothing to do. LiftLine uses that half-minute for something residents actually want to know.</p></div>
  <div class="grid grid--3">
    {card("bell", "Notices people actually read", "Replace paper notices with a live screen. Lift closures, water shut-offs, fire safety and community news reach every resident who travels in the lift.")}
    {card("train", "Leave at the right minute", "Line status and the next departures from the nearest station and bus stops, live, before residents reach the front door.")}
    {card("weather", "Weather at a glance", "Today's conditions, rain in the next hours and a seven-day forecast, sized to read across the lift car.")}
    {card("news", "Headlines and a ticker", "A lead story with its picture, the latest headlines, and a scrolling news ticker along the bottom of every screen.")}
    {card("refresh", "Always current, never stale", "Screens refresh themselves: departures every 30 seconds, notices every two minutes, weather hourly. A screen with nothing to show is skipped.")}
    {card("shield", "Calm when the internet drops", "The screen keeps the last good content and shows a clean &quot;We will be back soon&quot; card if the connection is lost, then recovers by itself.")}
  </div>
</div></section>

<section class="section" id="screens"><div class="wrap">
  <div class="section__head"><p class="eyebrow">The screens</p><h2>What residents see</h2><p class="lede">A live clock and the building's name across the top, rolling news along the bottom, and these screens in between.</p></div>
  <div class="device-row">
    <figure>{device("news", "LiftLine news screen with a lead story, picture and latest headlines")}<figcaption>Headlines<span>Lead story with picture</span></figcaption></figure>
    <figure>{device("weather", "LiftLine weather screen with seven-day forecast")}<figcaption>Weather<span>Now, rain and 7 days</span></figcaption></figure>
    <figure>{device("tube", "LiftLine Tube line status screen, disrupted lines first")}<figcaption>Line status<span>Disruptions first</span></figcaption></figure>
    <figure>{device("departures", "LiftLine live departures board for the nearest station with platforms and calling points")}<figcaption>Departures<span>Nearest station, live</span></figcaption></figure>
  </div>
  <div class="device-row" style="margin-top:34px">
    <figure>{device("notice", "LiftLine building notice from the estate manager")}<figcaption>Estate notice<span>From your manager</span></figcaption></figure>
    <figure>{device("notice-maint", "LiftLine scheduled maintenance notice")}<figcaption>Maintenance<span>Scheduled in advance</span></figcaption></figure>
    <figure>{device("notice-safety", "LiftLine fire safety notice")}<figcaption>Safety<span>Always worth repeating</span></figcaption></figure>
    <figure><div class="card" style="height:100%;display:flex;flex-direction:column;justify-content:center"><h3>Notices in between</h3><p>One building notice plays between each information screen, so your messages are never more than a screen away. <a href="/features/notices">More on notices</a>.</p></div></figure>
  </div>
</div></section>

<section class="section section--tight"><div class="wrap"><div class="grid grid--2">{photo_slot("Information screen on the wall of a real lift car")}{photo_slot("Close-up of a building notice on a lift screen")}</div></div></section>

<section class="section section--paper"><div class="wrap narrow">
  <h2>What is on a LiftLine information screen</h2>
  <p class="lede">Plain facts about each screen, where it comes from and how often it updates.</p>
  <table class="facts">
    <tr><th scope="row">News</th><td>A lead story with its picture plus the latest UK headlines, and a scrolling news ticker on every screen. Refreshed through the day.</td></tr>
    <tr><th scope="row">Weather</th><td>Current temperature and conditions, high and low, rain chance, wind, UV, sunrise or sunset, rain over the next hours and a seven-day forecast for the building's location. Updated hourly.</td></tr>
    <tr><th scope="row">Line status</th><td>London Underground, Overground, Elizabeth line and DLR status from Transport for London, with disrupted lines listed first. Skipped at night when every line is closed.</td></tr>
    <tr><th scope="row">Departures</th><td>Live departures from the estate's chosen nearest station, with platforms, calling points and minutes until due. Updated every 30 seconds.</td></tr>
    <tr><th scope="row">Buses</th><td>Live bus departures from the stops chosen for the estate on a map in the console.</td></tr>
    <tr><th scope="row">Building notices</th><td>The estate's own notices with pictures, scheduled start and end dates, optional per-lift targeting. Important notices have a red heading. Checked every two minutes.</td></tr>
    <tr><th scope="row">Screen order</th><td>Set in the cloud: one notice between each information screen, an advert (if any) once per cycle. How long each screen stays up is set per estate. Changes never need an app update.</td></tr>
    <tr><th scope="row">Coverage</th><td>News, weather and notices work anywhere in the UK. Live transport uses Transport for London data, so it covers buildings near TfL stations and bus stops.</td></tr>
  </table>
</div></section>

<section class="section section--navy"><div class="wrap">
  <div class="section__head"><p class="eyebrow">How it works</p><h2>Live in four steps</h2></div>
  <div class="steps" style="--n:4">
    <div class="step"><h3>Fit</h3><p>A portrait screen is wall-mounted in the lift car and connected to power and the internet. We survey the connectivity and provide a suitable solution.</p></div>
    <div class="step"><h3>Pair</h3><p>The screen shows a six-character code. Type it into the console and choose the building and lift.</p></div>
    <div class="step"><h3>Choose</h3><p>Pick the weather location and bus stops on a map and search for the nearest station.</p></div>
    <div class="step"><h3>Post</h3><p>Write notices with pictures, set when they start and end, and they appear in the lifts within minutes.</p></div>
  </div>
</div></section>
{faq_html}
{cta("Give your lifts a live information screen", topic="Digital information screen")}
'''
pages.append((page(P, "Digital information screen for lifts | LiftLine",
                   "A live digital information screen for your building's lifts: news, weather, Tube status and departures, plus the estate manager's notices. Managed from the cloud.",
                   body, [bc_ld, faq_ld, service_ld(P, "LiftLine digital information screen", "A wall-mounted screen in the lift car showing live news, weather, TfL line status and departures, and the building's own notices, managed from a web console.", "Digital signage for residential lifts")],
                   og_image="og-information.jpg"), "0.9", "monthly"))

# ═══════════════════════════════ PILLAR 2: ADVERTISING ═══════════════════════════════
P = "/lift-advertising-screens"
bc_html, bc_ld = breadcrumbs([("/", "Home"), (P, "Lift advertising")])
faq_html, faq_ld = faq_block(["ads_income", "ads_how", "ads_tracking", "notice_target", "totem", "cost"])
body = f'''{bc_html}
<section class="hero hero--pillar"><div class="wrap hero__grid">
  <div>
    <p class="eyebrow">Pillar 02 · Advertising revenue</p>
    <h1>Lift advertising screens that earn income for your building</h1>
    <p class="hero__sub">Every lift journey is a few seconds of undivided attention. LiftLine shows full-screen adverts between the information residents rely on. Choose a revenue share, where LiftLine sells the slots and shares the revenue with the building, or sell the space yourself and keep all of it.</p>
    <div class="btn-row"><a class="btn btn--primary" href="/contact" data-enquiry data-topic="Advertising income">Talk about advertising</a><a class="btn btn--ghost" href="#how">How adverts work</a></div>
    {trust(["Revenue share or keep 100%", "Scheduled per lift", "No tracking of residents"])}
  </div>
  <div class="hero__media" style="background:var(--navy);border-radius:24px;padding:28px">{ADMOCK}</div>
</div></section>

<section class="section section--paper"><div class="wrap">
  <div class="section__head"><p class="eyebrow">Benefits</p><h2>Why advertise in the lift?</h2></div>
  <div class="grid grid--3">
    {card("pound", "New income for the estate", "Screen time becomes advertising income: through a revenue share with LiftLine, or by selling the space yourself and keeping all of it. Either helps offset the cost of the screens and the service charge.")}
    {card("users", "A local, repeat audience", "The same residents ride the lift several times a day. That is exactly who a café, gym, dry cleaner or estate agent round the corner wants to reach.")}
    {card("image", "Full screen, nothing else", "Each advert fills the whole screen for its turn, with no competing content. Artwork can include a QR code that takes residents straight to the offer.")}
    {card("calendar", "Scheduled campaigns", "Every advert has a start date and an optional end date, so campaigns begin and end on their own.")}
    {card("target", "Choose the lifts", "Run an advert in every lift on the estate or only in particular lifts.")}
    {card("eye-off", "Respectful of residents", "No trackers, no cameras watching viewers, no resident data shared with advertisers. One advert per cycle keeps the screen useful first.")}
  </div>
</div></section>

<section class="section" id="how"><div class="wrap split">
  <div>
    <p class="eyebrow">How adverts are managed</p>
    <h2>Upload, schedule, done</h2>
    <p>Adverts are managed in the same LiftLine console as notices, by LiftLine or by the building's own managers.</p>
    <ol class="flow">
      <li><span class="flow__n">1</span><div><h3>Upload the artwork</h3><p>A single full-screen image per advert, in portrait. Add a QR code to the artwork if the advertiser has an offer.</p></div></li>
      <li><span class="flow__n">2</span><div><h3>Set the dates</h3><p>Choose when the advert starts and, if it is a campaign, when it ends.</p></div></li>
      <li><span class="flow__n">3</span><div><h3>Pick the lifts</h3><p>All lifts on the estate, or just the ones you choose.</p></div></li>
      <li><span class="flow__n">4</span><div><h3>It plays in turn</h3><p>Screens pick the advert up within minutes. One advert plays per rotation, after the information screens and a notice, and adverts take turns.</p></div></li>
    </ol>
  </div>
  <div>{console_mock([
        ("Tanner Street Coffee", "1 Dec 2026 – 31 Jan 2027 · All lifts", '<span class="pill pill--ok">LIVE</span>'),
        ("Riverside Gym · January offer", "2 Jan – 28 Feb 2027 · Lifts A, B", '<span class="pill pill--blue">SCHEDULED</span>'),
        ("Bermondsey Dry Cleaners", "1 Nov – 30 Nov 2026 · All lifts", '<span class="pill pill--warn">ENDED</span>'),
        ("Add an advert", "Image · start date · end date · lifts", '<span class="btn btn--primary btn--sm">+ New</span>'),
    ], "app.myliftline.com/adverts")}</div>
</div></section>

<section class="section section--navy"><div class="wrap split">
  <div>
    <p class="eyebrow">How the income works</p>
    <h2>Two ways to earn from your lift screens</h2>
    <p>Every LiftLine screen can carry adverts, and the building chooses how the advertising is sold.</p>
    <p>Because residents keep seeing the news, transport and notices in between, the screen stays something people want to look at, which is what makes the advertising worth paying for.</p>
    <div class="btn-row"><a class="btn btn--light" href="/contact" data-enquiry data-topic="Advertising income">Discuss advertising for your building</a></div>
  </div>
  <div class="grid" style="gap:16px">
    <div class="card"><p class="eyebrow">Option A</p><h3>Revenue share</h3><p>LiftLine sells the advert slots on your lift screens and shares the revenue with the building. You do not need to find advertisers yourself.</p></div>
    <div class="card"><p class="eyebrow">Option B</p><h3>Sell it yourself, keep it all</h3><p>The building sells the advertising space directly, for example to local businesses it already knows, and keeps all of the revenue. You upload and schedule the adverts in the console.</p></div>
  </div>
</div></section>

<section class="section section--tight"><div class="wrap">
  <div class="grid grid--4">
    <div class="card"><h3>Lift screens</h3><p>Portrait screens in each lift car. Adverts appear once per rotation.</p></div>
    <div class="card"><h3>Lobby totems</h3><p>On large portrait lobby screens, adverts play full bleed, edge to edge.</p></div>
    <div class="card"><h3>Images</h3><p>Adverts are still images. Artwork sizes are supplied for your screens.</p></div>
    <div class="card"><h3>Your control</h3><p>Nothing appears unless it has been added in your estate's console.</p></div>
  </div>
  <div class="grid grid--2" style="margin-top:20px">{photo_slot("A real advert playing on a lift screen")}{photo_slot("Advert on a lobby totem")}</div>
</div></section>
{faq_html}
{cta("Turn lift journeys into income for the building", "Tell us about your building and we will show you how adverts look on the screens and how advertising could work for your estate.", topic="Advertising income")}
'''
pages.append((page(P, "Lift advertising screens: income for your building | LiftLine",
                   "Earn income from your building's lifts: LiftLine sells the advert slots and shares the revenue, or you sell the space and keep it all. Full-screen adverts, scheduled per lift.",
                   body, [bc_ld, faq_ld, service_ld(P, "LiftLine lift advertising", "Full-screen adverts on lift screens in residential buildings, scheduled per lift with start and end dates. Two income models: revenue share (LiftLine sells the slots and shares the revenue with the building) or the building sells the space itself and keeps all the revenue.", "Lift advertising")],
                   og_image="og-advertising.jpg"), "0.9", "monthly"))

# ═══════════════════════════════ PILLAR 3: EMERGENCY ═══════════════════════════════
P = "/lift-emergency-intercom"
bc_html, bc_ld = breadcrumbs([("/", "Home"), (P, "Emergency intercom")])
faq_html, faq_ld = faq_block(["no_sim", "switchoff", "how_call", "monitored", "who_answers", "false", "spoken", "internet", "recorded", "photos", "signage", "alarm_button", "test_mode", "cost"])
body = f'''{bc_html}
<section class="hero hero--pillar"><div class="wrap hero__grid">
  <div>
    <p class="eyebrow">Pillar 03 · Emergency intercom</p>
    <h1>A two-way emergency intercom in the lift, over the internet</h1>
    <p class="hero__sub">A passenger presses the emergency button on the LiftLine screen, or the lift's own alarm button, confirms, and is put through by voice to the number you choose. No SIM cards and no mobile signal: the call uses Voice over IP over the building's connection. At the same moment an urgent email with photos goes to your team.</p>
    <div class="btn-row"><a class="btn btn--primary" href="/contact" data-enquiry data-topic="Emergency intercom">Book a demo</a><a class="btn btn--ghost" href="#flow">How a call works</a></div>
    {trust(["No SIM cards", "No phone line needed", "Voice over IP, high-quality audio", "Monitored 24/7", "False-alarm protection"])}
  </div>
  <div class="hero__media"><div style="max-width:380px;margin:0 auto">{EC_CONFIRM}</div></div>
</div></section>

<section class="section section--paper"><div class="wrap">
  <div class="section__head"><p class="eyebrow">Benefits</p><h2>Why add an emergency intercom to the lift screen?</h2></div>
  <div class="grid grid--3">
    {card("phone", "Speak to a real person", "A two-way voice call from the lift to the number you nominate: concierge, managing agent, lift company or monitoring centre. A backup number is tried if nobody answers.", red=True)}
    {card("wifi", "Voice over IP, no SIM card", "The call uses Voice over IP over the building's internet connection from the screen already in the lift: high-quality audio, no SIM card and no extra phone line to the lift car.", red=True)}
    {card("voice", "Spoken guidance", "A calm spoken instruction tells the passenger exactly what to do, and a second message confirms the call is being made.", red=True)}
    {card("shield", "False-alarm protection", "One press calls nobody. The passenger confirms by tapping Confirm or holding the button for five seconds; unconfirmed presses cancel after 20 seconds.", red=True)}
    {card("mail", "Urgent email alerts", "A high-priority email names the building, lift and time, who is being called, and attaches the photos from the press.", red=True)}
    {card("camera", "Press photos and signage", "Three still photos from the screen's front camera on every press, so you can see what is happening and trace misuse. We can supply customised lift signage on request, such as emergency-button and camera notices.", red=True)}
  </div>
</div></section>

<section class="section" id="no-sim"><div class="wrap">
  <div class="section__head"><p class="eyebrow">No SIM cards</p><h2>Why we don&rsquo;t use SIM cards</h2>
  <p class="lede">Many lift emergency diallers rely on a SIM card and the mobile network. LiftLine deliberately does not, because a SIM in a lift brings problems that nobody in the building can fix.</p></div>
  <div class="grid grid--3">
    {card("refresh", "SIMs need looking after", "A SIM and its contract have to be maintained and renewed, and someone has to monitor that it still works. When a contract lapses or a SIM is deactivated, the dialler can fail silently.", red=True)}
    {card("signal", "Weak or no signal in lifts", "A lift car is a metal box in a concrete shaft. Mobile signal there is often weak or absent, and it can change as the car moves between floors.", red=True)}
    {card("shield", "Outages outside anyone&rsquo;s control", "Local mobile network problems, mast faults and outages are outside the building&rsquo;s control, and ours, and they rarely announce themselves.", red=True)}
  </div>
  <div class="callout"><strong>What LiftLine uses instead: Voice over IP</strong>
  <p>The emergency call uses Voice over IP over the building&rsquo;s internet connection to the lift, from the LiftLine screen already in the car. That gives a dependable, always-on connection, high-quality two-way audio, and monitoring 24/7: every screen and alarm box reports in automatically, and our team is alerted if one goes quiet.</p></div>
</div></section>

<section class="section section--navy" id="switch-off"><div class="wrap">
  <div class="section__head"><p class="eyebrow">The digital switchover and lifts</p>
  <h2>Lift phone line switch-off: why a GSM lift dialler is not always the answer</h2>
  <p class="lede">BT and Openreach are switching off the old analogue (copper) telephone network. Many lift emergency diallers depend on those lines, which has driven a rush to retrofit mobile-network (GSM and 4G) autodiallers into lifts.</p></div>
  <div class="grid grid--3">
    <div class="card"><h3>Mobile signal and lifts don't mix well</h3><p>Mobile autodiallers have proved unreliable in practice. A lift car is a metal box in a concrete shaft, and signal there is often weak or absent, especially in tall buildings and even in some smaller ones.</p></div>
    <div class="card"><h3>Fitted and forgotten</h3><p>An autodialler is often installed and then left. In our surveys we have found that the existing emergency diallers in buildings where LiftLine has been fitted were unmonitored and unmanaged, and some had not worked since they were installed.</p></div>
    <div class="card"><h3>Faults found before they matter</h3><p>LiftLine's two-way intercom uses Voice over IP over the building's internet connection, with no SIM card, and we have tested it end to end and found it effective and reliable. Its screens and alarm boxes are checked automatically around the clock, so a fault is reported to us rather than discovered when someone is trapped.</p></div>
  </div>
  <div class="split" style="margin-top:44px;align-items:start">
    <div>
      <h3 style="font-size:1.4rem">Looking for a lift autodialler replacement?</h3>
      <p>LiftLine puts a two-way emergency intercom on the screen already in the lift. There is no SIM card to maintain and no dependence on a phone line or on mobile signal inside the lift car: the call uses Voice over IP, with high-quality audio, anywhere the building has an internet connection to the lift.</p>
      <div class="btn-row"><a class="btn btn--light" href="/contact" data-enquiry data-topic="Emergency intercom">Ask about the switchover</a></div>
    </div>
    <div>
      <h3 style="font-size:1.4rem">What is monitored, around the clock</h3>
      <ul class="checks">
        <li><strong>Each screen</strong> reports in regularly. If one stops reporting for 20 minutes (off, app closed or no internet connection), our team is alerted, and again when it is back.</li>
        <li><strong>Each alarm box</strong> sends a heartbeat every five seconds. Lost for a minute, it is reported and we are emailed, then again on recovery.</li>
        <li><strong>In the console:</strong> every screen's last contact, plus warnings if its volume is low or its microphone or camera is blocked.</li>
      </ul>
    </div>
  </div>
</div></section>

<section class="section" id="flow"><div class="wrap split">
  <div>
    <p class="eyebrow">Step by step</p>
    <h2>What happens when the button is pressed</h2>
    <ol class="flow">
      <li class="is-red"><span class="flow__n">1</span><div><h3>Press</h3><p>The passenger presses the red emergency button on the screen, or the lift's own alarm button through the <a href="/features/alarm-button">LiftLine alarm box</a>. Background music stops at once, the screen turns red and a spoken instruction plays. The front camera takes three still photos.</p></div></li>
      <li class="is-red"><span class="flow__n">2</span><div><h3>Confirm</h3><p>"Are you trapped in the lift?" The passenger taps Confirm, or presses and holds the button for at least five seconds. Holding the lift's alarm button for five seconds also confirms.</p></div></li>
      <li class="is-red"><span class="flow__n">3</span><div><h3>Call</h3><p>The screen calls your emergency number over the internet. The person who answers hears "Emergency call from LiftLine. A passenger reports being trapped in the lift at [building, lift]. Connecting you now." and is then connected to the passenger. No answer within about 25 seconds, and the backup number is tried.</p></div></li>
      <li class="is-red"><span class="flow__n">4</span><div><h3>Alert</h3><p>An urgent email goes to everyone on the estate's alert list, with the photos attached, at the same time as the call.</p></div></li>
      <li><span class="flow__n">5</span><div><h3>Or cancel</h3><p>If the passenger taps Cancel, or nobody confirms within 20 seconds, the alert stands down by itself. The press is logged; nobody is called.</p></div></li>
    </ol>
  </div>
  <div><div style="max-width:300px;margin:0 auto 28px">{EC_CALL}</div>{console_mock([
        ("Emergency call", "Shown on this estate's lift screens", '<span class="toggle"></span>'),
        ("Emergency number", "Concierge · 020 0000 0000", '<span class="pill pill--ok">SET</span>'),
        ("Backup number", "Tried if nobody answers", '<span class="pill pill--ok">SET</span>'),
        ("Alert emails", "concierge@ · facilities@", '<span class="pill pill--blue">2</span>'),
        ("Test mode", "Calls and emails marked TEST", '<span class="toggle toggle--off"></span>'),
        ("Show on-screen button", "Off if an alarm box is fitted", '<span class="toggle"></span>'),
    ], "app.myliftline.com/estates/riverside-court")}</div>
</div></section>

<section class="section section--paper"><div class="wrap narrow">
  <h2>LiftLine emergency intercom: the facts</h2>
  <table class="facts">
    <tr><th scope="row">How the call travels</th><td>Two-way Voice over IP from the lift's LiftLine screen (its microphone and speaker) to an ordinary UK phone number, with high-quality audio.</td></tr>
    <tr><th scope="row">SIM card</th><td>None. LiftLine does not use SIM cards, so there is no SIM or mobile contract to maintain, renew or monitor, and no reliance on mobile signal in the lift.</td></tr>
    <tr><th scope="row">Who is called</th><td>A main number and an optional backup, set per estate. UK mobiles and landlines; premium-rate numbers are refused.</td></tr>
    <tr><th scope="row">Starting a call</th><td>On-screen emergency button, or the lift's alarm button via the LiftLine alarm box.</td></tr>
    <tr><th scope="row">Confirming</th><td>Tap Confirm, or hold the button for at least five seconds. Unconfirmed presses cancel automatically after 20 seconds.</td></tr>
    <tr><th scope="row">Spoken guidance</th><td>A spoken instruction on press, and a spoken confirmation when the call is being made. English.</td></tr>
    <tr><th scope="row">Alerts</th><td>Urgent, high-priority email to the estate's alert list when a call is confirmed, with building, lift, time, who is being called and the photos.</td></tr>
    <tr><th scope="row">Photos</th><td>Three still photos from the front camera on every press (not video). Attached to the email; deleted after 90 days.</td></tr>
    <tr><th scope="row">Signage</th><td>Customised lift signage on request, for example how to use the emergency button and a notice that the camera takes photos when it is pressed.</td></tr>
    <tr><th scope="row">Recording</th><td>Calls are not recorded. Presses, confirmations and call outcomes are kept in an audit log.</td></tr>
    <tr><th scope="row">Music</th><td>Any background music stops the moment the button is pressed and resumes a few seconds after the emergency ends.</td></tr>
    <tr><th scope="row">Monitoring</th><td>Automated checks 24/7: our team is alerted if a screen stops reporting for 20 minutes or an alarm box is lost for a minute, and again when it recovers.</td></tr>
    <tr><th scope="row">Health checks</th><td>The console warns if a screen's volume is low, or its microphone or camera is blocked, and shows each alarm box's status.</td></tr>
    <tr><th scope="row">Phone line</th><td>None needed. The call runs over the building's internet connection, so it does not depend on the analogue phone network, a SIM card or mobile signal in the lift.</td></tr>
    <tr><th scope="row">Testing</th><td>Test mode marks calls and emails as a test. The on-screen button can be hidden where an alarm box is fitted.</td></tr>
  </table>
  <div class="grid grid--2" style="margin:28px 0">{photo_slot("Emergency button on a real lift screen")}{photo_slot("Lift alarm button with LiftLine signage")}</div>
  <div class="callout"><strong>If the internet connection is down</strong>
  <p>The call travels over the building's internet connection. Without one, the screen tells the passenger the call did not connect and directs them to the lift's alarm button.</p></div>
</div></section>
{faq_html}
{cta("Add a way to call for help to every lift", "Book a demo and we will place a test call from a LiftLine screen, show you the alert email and photos, and talk through who should answer for your building.", topic="Emergency intercom")}
'''
pages.append((page(P, "Lift emergency intercom over the internet | LiftLine",
                   "A two-way lift emergency intercom using Voice over IP, monitored 24/7: no SIM cards, no phone line, no reliance on mobile signal. High-quality audio, spoken guidance, false-alarm protection, urgent alerts with photos.",
                   body, [bc_ld, faq_ld, service_ld(P, "LiftLine emergency intercom", "A two-way emergency voice call over the internet from the lift's LiftLine screen to a nominated UK phone number, with backup number, spoken guidance, confirmation to prevent false alarms, press photos and urgent email alerts.", "Lift emergency communication")],
                   og_image="og-emergency.jpg"), "0.9", "monthly"))

# ═══════════════════════════════ VISITOR FLOOR ACCESS (Andrew, 1 Dec 2026) ═══════════════════════════════
def phone_shot(name, alt):
    return f'<figure class="phone-fig"><img src="/assets/access/{name}.webp" width="390" height="844" loading="lazy" alt="{alt}"></figure>'

def photo(name, alt, eager=False):
    return (f'<figure class="totem-fig"><img src="/assets/access/{name}.webp" srcset="/assets/access/{name}-800.webp 800w, /assets/access/{name}.webp 1536w" '
            f'sizes="(max-width: 900px) 100vw, 560px" width="1536" height="1024" {"fetchpriority=\"high\"" if eager else "loading=\"lazy\""} alt="{alt}"><figcaption>Illustration</figcaption></figure>')

P = "/lift-visitor-access"
bc_html, bc_ld = breadcrumbs([("/", "Home"), (P, "Visitor access")])
faq_html, faq_ld = faq_block(["va_problem", "va_what", "va_estate", "va_delivery", "va_existing", "va_control", "va_unit", "app_enrol", "app_share"])
body = f'''{bc_html}
<section class="hero hero--pillar"><div class="wrap hero__grid">
  <div>
    <p class="eyebrow">New · Guest passes</p>
    <h1>Guests straight to the right floor, without anyone coming down</h1>
    <p class="hero__sub">In modern buildings with access control in the lift, residents have to come down to collect their guests, or the concierge has to walk each guest to the lift and present a fob for the right floor. With LiftLine, residents issue guest passes from the app: a QR code or PIN that takes the guest up to their floor, for a seamless, frictionless arrival.</p>
    <div class="btn-row"><a class="btn btn--primary" href="/contact" data-enquiry data-topic="Visitor access">Ask about visitor access</a><a class="btn btn--ghost" href="#how">How it works</a></div>
    {trust(["Guest passes from the app", "QR code or PIN", "Short-term delivery PINs", "Estate-wide access in some installations"])}
  </div>
  <div class="hero__media">{photo("lift-scan", "Illustration: a visitor holding a QR code on her phone up to the LiftLine screen in a lift", eager=True)}</div>
</div></section>

<section class="section section--paper" id="problem"><div class="wrap">
  <div class="section__head"><p class="eyebrow">The problem</p><h2>Access-controlled lifts make every guest a job for someone</h2>
  <p class="lede">Lifts that only go to a floor when a resident presents a fob keep buildings secure, but they leave guests stuck in the lobby.</p></div>
  <div class="grid grid--3">
    {card("users", "Residents come down", "A resident expecting a guest has to go down to the lobby, collect them and ride back up with them, every time.")}
    {card("lock", "The concierge walks them up", "Or the concierge leaves the desk, walks the guest to the lift and presents a fob to select the right floor.")}
    {card("check", "Guest passes fix it", "Residents issue a guest pass from the app. The guest scans it or types the PIN in the lift and goes straight up: seamless and frictionless for everyone.")}
  </div>
</div></section>

<section class="section" id="how"><div class="wrap">
  <div class="section__head"><p class="eyebrow">How it works</p><h2>Three steps, nobody waiting in reception</h2></div>
  <div class="grid grid--3">
    {card("users", "1. The resident issues a guest pass", "In the LiftLine app the resident names the guest, chooses single use or multi-use and the times it is valid, and shares it by message. The pass carries a QR code and a PIN.")}
    {card("camera", "2. The visitor scans or types", "In the lift, the visitor holds the QR code up to the screen&rsquo;s camera, with a live picture to line it up, or types the PIN on the keypad.")}
    {card("check", "3. The lift goes to that floor", "LiftLine checks the pass and enables that one floor for the trip. A single-use pass then stops working; a multi-use pass works until it expires.")}
  </div>
</div></section>

<section class="section section--navy" id="estate-wide"><div class="wrap">
  <div class="section__head"><p class="eyebrow">Estate-wide access</p><h2>From the front door to the apartment, on one guest pass</h2>
  <p class="lede">Our implementations have gone as far as estate-wide access. In some installations the same guest pass lets the guest in through the entrance doors, through internal doors and into the lift, straight to the resident&rsquo;s apartment.</p></div>
  <div class="grid grid--3">
    <div class="card"><h3>Entrance doors</h3><p>The guest scans their pass at the building entrance and the door opens for them, within the times the resident chose.</p></div>
    <div class="card"><h3>Internal doors and lifts</h3><p>The same pass opens the internal doors on the way and enables the lift to the resident&rsquo;s floor, and nowhere else.</p></div>
    <div class="card"><h3>The resident is notified</h3><p>At each point the resident gets an in-app and push notification, so they know exactly when their guest has arrived and where they are.</p></div>
  </div>
  <p class="fig-note" style="margin-top:20px;color:#B8C7DA">What is possible depends on each building&rsquo;s existing doors and access control, which we survey first.</p>
</div></section>

<section class="section section--paper"><div class="wrap">
  <div class="section__head"><p class="eyebrow">The LiftLine resident app</p><h2>Visitor passes in a few taps</h2>
  <p class="lede">Residents control who can reach their floor and when. They send passes by iMessage, WhatsApp, email or any messaging app, guests can add them to Apple Wallet or Google Wallet, and every pass can be cancelled at once from the app.</p></div>
  <div class="phones">{phone_shot("create", "Resident app: creating a single-use visitor pass for Floor 12, valid today 14:00 to 18:00")}{phone_shot("pass", "Resident app: a visitor pass showing a QR code and a six-digit PIN")}{phone_shot("delivery", "Resident app: a 30-minute delivery PIN for a food delivery rider")}</div>
  <div class="split" style="margin-top:56px">
    <div>
      <h3 style="font-size:1.4rem">As LiftLine, or as your estate&rsquo;s own app</h3>
      <p>The resident app is available as LiftLine, or custom-branded for your development. Either way, the estate decides who joins: residents scan a joining QR code held by the concierge, and the estate team approves each one.</p>
      <p>Avantgarde Place in Shoreditch is a good example: its residents&rsquo; app carries the estate&rsquo;s own name and look, and alongside guest passes and delivery PINs it has the concierge chat, building information, a resident ID and local departures.</p>
      <div class="btn-row"><a class="btn btn--primary" href="/resident-app">See the resident app</a></div>
    </div>
    <div class="phones phones--pair">{app_shot("access-guests", "Avantgarde Place app: guests and deliveries, with a New guest code button and upcoming guest passes")}{app_shot("delivery-pin", "Avantgarde Place app: a delivery code with a six-digit PIN and Send to the driver")}</div>
  </div>
  <p class="fig-note">Right: Avantgarde Place, a custom-branded estate app. Demo account.</p>
</div></section>

<section class="section"><div class="wrap">
  <div class="split">
    <div>
      <p class="eyebrow">Food and parcel deliveries</p>
      <h2>Short-term PINs for delivery riders</h2>
      <p>Riders from Uber Eats, Deliveroo, Just Eat and couriers often cannot get past the lobby, so residents come down or food goes cold. With LiftLine a resident creates a delivery PIN in seconds, valid for one trip and a short time such as 30 minutes, and pastes it into the delivery app&rsquo;s note for the rider.</p>
      <ul class="checks">
        <li><strong>One floor only:</strong> the PIN takes the rider to the resident&rsquo;s floor and nowhere else.</li>
        <li><strong>Expires on its own:</strong> after one trip or when the time runs out, whichever comes first.</li>
        <li><strong>No app for the rider:</strong> they just type the PIN on the lift screen.</li>
      </ul>
    </div>
    {photo("rider-pin", "Illustration: a food delivery rider typing a PIN on the LiftLine screen in a lift")}
  </div>
</div></section>

<section class="section section--paper"><div class="wrap">
  <div class="section__head"><p class="eyebrow">In the lift</p><h2>On the LiftLine screen, or the Lift Reader</h2>
  <p class="lede">Visitors scan or type on the LiftLine screen already in the lift. For lifts that only need access control, the compact LiftLine Lift Reader, with its own touch screen and camera, does the same job.</p></div>
  <div class="device-row">
    <figure><div class="device"><img src="/assets/access/lift-screen.webp" width="600" height="800" loading="lazy" decoding="async" alt="LiftLine lift screen: scan a visitor QR code or enter a PIN"></div><figcaption>Scan a QR code or enter a PIN<span>Live camera picture to line the code up</span></figcaption></figure>
    <figure><div class="device"><img src="/assets/access/pinpad.webp" width="600" height="800" loading="lazy" decoding="async" alt="LiftLine lift screen: large PIN keypad for delivery riders"></div><figcaption>Large keypad for PINs<span>Easy with gloves or full hands</span></figcaption></figure>
    <figure><div class="device"><img src="/assets/access/granted.webp" width="600" height="800" loading="lazy" decoding="async" alt="LiftLine lift screen: access granted, press floor 12"></div><figcaption>Access granted<span>Shows the floor and who the pass is from</span></figcaption></figure>
  </div>
  <div class="split" style="margin-top:56px">
    <div>
      <h3 style="font-size:1.4rem">The LiftLine Lift Reader</h3>
      <p>A compact QR and PIN reader, 76 x 143 mm, with a 2.8-inch touch screen, a live camera picture and a status light. One hidden network cable powers and connects it, and it fits a standard UK single back box. It reads the same guest passes and delivery PINs as the LiftLine screen.</p>
      <div class="btn-row"><a class="btn btn--primary" href="/lift-qr-reader">The Lift Reader</a></div>
    </div>
    {reader_img("reader-phone", "A guest holding a phone with a lift pass QR code up to the LiftLine Lift Reader")}
  </div>
</div></section>

<section class="section"><div class="wrap">
  <div class="section__head"><p class="eyebrow">Control and safety</p><h2>Built for managed residential buildings</h2></div>
  <div class="grid grid--3">
    {card("calendar", "Time windows", "Passes are valid only between the times the resident sets. Multi-use passes suit cleaners, carers and regular visitors.")}
    {card("lock", "One floor, one building", "A pass opens only the resident&rsquo;s own floor, in their own building. It cannot be used to reach other floors.")}
    {card("refresh", "Cancel instantly", "Residents cancel a pass in the app and it stops working straight away.")}
    {card("list", "Full audit trail", "Every scan and PIN is logged with the lift and time, visible to the estate manager in the LiftLine console.")}
    {card("shield", "Safety circuits untouched", "LiftLine only enables a floor call. Fire service and emergency operation work exactly as before. Your lift contractor wires it in.")}
    {card("users", "Works with resident fobs", "Where floors are already restricted to residents, guest passes run alongside the existing fobs, so residents keep using theirs.")}
  </div>
</div></section>
{faq_html}
{cta("Let residents issue guest passes", "Book a demo and we will show you the resident app, a guest pass and a delivery PIN working in the lift, and talk through your building&rsquo;s lifts and access control.", topic="Visitor access")}
'''
pages.append((page(P, "Lift visitor access: QR codes and PINs for residents' floors | LiftLine",
                   "No more coming down to collect guests: residents issue guest passes from the LiftLine app and the lift takes the guest to their floor. Estate-wide door and lift access in some installations. Delivery PINs too.",
                   body, [bc_ld, faq_ld, service_ld(P, "LiftLine visitor floor access", "Visitor passes created by residents in the LiftLine app (QR code and PIN, single use or multi-use, time-limited) that let a visitor or delivery rider select the resident's floor in an access-controlled lift.", "Lift access control")]), "0.9", "monthly"))


# ═══════════════════════════════ LIFT READER (Andrew, 7 Dec 2026) ═══════════════════════════════
P = "/lift-qr-reader"
bc_html, bc_ld = breadcrumbs([("/", "Home"), ("/lift-visitor-access", "Visitor access"), (P, "Lift Reader")])
faq_html, faq_ld = faq_block(["rd_what", "rd_vs_screen", "rd_install", "rd_finish", "va_existing", "va_control"])
body = f"""{bc_html}
<section class="hero hero--pillar"><div class="wrap hero__grid">
  <div>
    <p class="eyebrow">LiftLine Lift Reader</p>
    <h1>A QR code and PIN reader for the lift, and nothing else</h1>
    <p class="hero__sub">The LiftLine Lift Reader is a compact access reader for the lift car. A guest scans the QR code from their pass, or types a 6-digit PIN, and the lift enables the floor that pass allows. It is the choice for estates that want access control in the lift without the full LiftLine screen.</p>
    <div class="btn-row"><a class="btn btn--primary" href="/contact" data-enquiry data-topic="Lift Reader">Ask about the Lift Reader</a><a class="btn btn--ghost" href="#how">How it works</a></div>
    {trust(["Scan a QR or type a PIN", "One floor per pass", "One hidden cable", "Every use logged"])}
  </div>
  <div class="hero__media">{reader_img("reader-black-sq", "The LiftLine Lift Reader in satin black with a gold logo, mounted in a lift, showing a live camera picture of a guest QR code", eager=True)}</div>
</div></section>

<section class="section section--paper" id="how"><div class="wrap">
  <div class="section__head"><p class="eyebrow">How it works</p><h2>Scan, see the floor, press the button</h2></div>
  <div class="grid grid--3">
    {card("users", "1. A resident sends a pass", "In the resident app, a resident creates a guest QR pass or a delivery PIN for their floor and sends it by iMessage, WhatsApp, email or any messaging app.")}
    {card("camera", "2. The guest scans or types", "In the lift, the guest holds the QR code up to the reader. The live camera picture on the screen helps them line it up. Delivery riders tap PIN and type their 6 digits.")}
    {card("check", "3. That floor is enabled", "The reader checks the pass, the screen turns green with the floor number, and the lift lets the guest select that floor. A refused or expired pass is shown in red.")}
  </div>
</div></section>

<section class="section"><div class="wrap">
  <div class="split">
    <div>
      <p class="eyebrow">Reader or screen?</p>
      <h2>The alternative to the full LiftLine screen</h2>
      <p>The LiftLine screen is a large wall-mounted display that does several jobs at once: live information and notices, advertising income, the two-way emergency intercom, and visitor access. Some estates only want one of those: control over who reaches each floor.</p>
      <p>For them, the Lift Reader does that one job, in a fraction of the space. It reads exactly the same passes and PINs, reports to the same console, and can sit alongside LiftLine screens in other lifts on the same estate.</p>
      <ul class="checks">
        <li><strong>Choose the Lift Reader</strong> when you want guest passes and delivery PINs in the lift, and nothing else.</li>
        <li><strong>Choose the <a href="/digital-information-screen">LiftLine screen</a></strong> when you also want information, notices, adverts and the <a href="/lift-emergency-intercom">emergency intercom</a>. The Lift Reader does not provide those.</li>
      </ul>
    </div>
    {reader_img("reader-front", "Front of the LiftLine Lift Reader: camera, 2.8-inch touch screen, status light and recessed logo, 76 mm wide and 143 mm tall")}
  </div>
</div></section>

<section class="section section--paper"><div class="wrap">
  <div class="section__head"><p class="eyebrow">Features and benefits</p><h2>Designed for the lift car</h2></div>
  <div class="grid grid--3">
    {card("camera", "Live camera picture", "Guests see themselves line up the QR code on the screen, so it reads first time, even from a phone held at an angle.")}
    {card("tablet", "2.8-inch touch screen", "Clear prompts, a large PIN keypad for riders, and a green or red result with the floor number.")}
    {card("signal", "Status light", "A light line under the screen shows at a glance that the reader is ready, and whether a pass was accepted.")}
    {card("lock", "One floor per pass", "A pass enables only the floor it allows, in its own building, and only within the times the resident set.")}
    {card("list", "Every use logged", "Each scan and PIN is recorded with the lift and time, and the estate manager sees it in the LiftLine console.")}
    {card("shield", "Safety circuits untouched", "The reader only enables a floor call. Fire service and emergency operation work exactly as before. Your lift contractor wires it in.")}
    {card("wifi", "One cable, hidden", "A single network cable powers and connects the reader. It comes straight out of the wall behind it, so nothing runs across the lift wall.")}
    {card("check", "Neat, tamper-resistant fixing", "It slides onto a wall plate that fits a standard UK single back box, with no screws visible on the front.")}
    {card("refresh", "Same passes, same console", "It reads the same guest passes and delivery PINs as the LiftLine screen, and is managed from the same console.")}
  </div>
</div></section>

<section class="section"><div class="wrap">
  <div class="section__head"><p class="eyebrow">Two finishes</p><h2>Satin black and gold, or warm white</h2>
  <p class="lede">Both have a glass-smooth face plate and a recessed LiftLine logo, and lean back slightly so the screen faces the person in front of it.</p></div>
  <div class="grid grid--2">
    {reader_img("reader-black-sq", "LiftLine Lift Reader in satin black with a gold logo and camera ring", cap="Satin black, gold logo and accent ring")}
    {reader_img("reader-white-sq", "LiftLine Lift Reader in warm white with a charcoal face, showing Welcome, Floor 18 available", cap="Warm white, charcoal face")}
  </div>
</div></section>

<section class="section section--paper"><div class="wrap">
  <div class="split">
    <div>
      <p class="eyebrow">Installation</p>
      <h2>One cable, straight into the wall</h2>
      <p>The reader is powered and connected by one network cable. The cable comes out of a small hole in the wall hidden behind the reader and plugs straight in, so there is no trunking on the lift wall. The reader fixes to a wall plate on wall plugs or a standard UK single back box.</p>
      <p>Your lift contractor connects the floor enable to the lift controller, the same way as for the LiftLine screen. We survey the internet connectivity at each building and provide a suitable solution.</p>
    </div>
    {reader_img("reader-wall", "Seen from behind the wall: the network cable runs up inside the wall and plugs straight into the back of the Lift Reader through a hidden hole")}
  </div>
</div></section>

<section class="section"><div class="wrap narrow">
  <div class="section__head"><p class="eyebrow">Specification</p><h2>Lift Reader at a glance</h2></div>
  <table class="facts">
    <tr><th>Size</th><td>76 mm wide, 143 mm tall, 38.5 mm deep at the base. The face leans back 15&deg; towards the user.</td></tr>
    <tr><th>Screen</th><td>2.8-inch colour touch screen, glass flush with the face</td></tr>
    <tr><th>Reads</th><td>QR codes from the resident app&rsquo;s guest passes (on screen or in Apple Wallet or Google Wallet), and 6-digit PINs</td></tr>
    <tr><th>Camera</th><td>Autofocus camera with a live picture on the screen</td></tr>
    <tr><th>Status light</th><td>Colour light line under the screen</td></tr>
    <tr><th>Power and network</th><td>One network cable (power over Ethernet), entering from behind</td></tr>
    <tr><th>Mounting</th><td>Wall plate on wall plugs or a standard UK single back box; no screws visible on the front</td></tr>
    <tr><th>Finishes</th><td>Satin black with gold logo; warm white with charcoal face</td></tr>
    <tr><th>Lift connection</th><td>Enables a floor call only; wired in by your lift contractor; safety circuits untouched</td></tr>
    <tr><th>Management</th><td>LiftLine console: every use logged, passes cancelled at once</td></tr>
    <tr><th>Pricing</th><td>Pricing available on request</td></tr>
  </table>
</div></section>
{faq_html}
{cta("Add guest access to your lifts", "Book a demo and we will show you the Lift Reader, the resident app and a guest pass working end to end, and talk through your building&rsquo;s lifts.", topic="Lift Reader")}
"""
pages.append((page(P, "Lift QR code and PIN reader for guest floor access | LiftLine Lift Reader",
                   "The LiftLine Lift Reader is a compact QR code and PIN reader for the lift car: guests scan their pass or type a PIN and the lift enables their host's floor. One hidden cable, two finishes.",
                   body, [bc_ld, faq_ld]), "0.9", "monthly"))

# ═══════════════════════════════ RESIDENT APP (Andrew, 7 Dec 2026) ═══════════════════════════════
P = "/resident-app"
bc_html, bc_ld = breadcrumbs([("/", "Home"), ("/lift-visitor-access", "Visitor access"), (P, "Resident app")])
faq_html, faq_ld = faq_block(["app_what", "app_enrol", "app_share", "app_brand", "va_delivery", "va_control"])
body = f"""{bc_html}
<section class="hero hero--pillar"><div class="wrap hero__grid">
  <div>
    <p class="eyebrow">The LiftLine resident app</p>
    <h1>A resident app for your estate, as LiftLine or in your own brand</h1>
    <p class="hero__sub">No more coming down to collect guests, or asking the concierge to walk them to the lift. The resident app is how lift access works day to day. The estate decides who joins. Approved residents create guest QR passes and delivery PINs for their own floor, send them by iMessage, WhatsApp or email, and their guests can keep them in Apple Wallet or Google Wallet.</p>
    <div class="btn-row"><a class="btn btn--primary" href="/contact" data-enquiry data-topic="Resident app">Ask about the resident app</a><a class="btn btn--ghost" href="#example">See an example</a></div>
    {trust(["Estate approves every resident", "Guest passes and delivery PINs", "Apple Wallet and Google Wallet", "Your brand, or LiftLine"])}
  </div>
  <div class="hero__media"><div class="phones phones--pair">{app_shot("home", "Avantgarde Place app home screen: lift access with 2 guest codes and 1 delivery code active, resident ID, concierge and emergency information")}{app_shot("guest-pass", "Avantgarde Place app: guest code for Sam Taylor, tomorrow 18:00 to 23:30, lift to floor 18, with QR code and Add to Apple Wallet")}</div>
  <p class="fig-note">Avantgarde Place, a custom-branded estate app. Demo account.</p></div>
</div></section>

<section class="section section--paper"><div class="wrap">
  <div class="section__head"><p class="eyebrow">1 · Joining</p><h2>Only genuine residents get in</h2>
  <p class="lede">The estate holds a joining QR code, normally at the concierge desk. Residents scan it in the app to ask to join, so nobody can sign up from outside the building.</p></div>
  <div class="split">
    <div class="grid" style="gap:16px">
      {card("camera", "Concierge-held joining code", "A resident asks the concierge for the joining code, scans it in the app and adds their name and flat. It works only for that estate.")}
      {card("check", "The estate approves each resident", "The estate team checks each request and approves it, setting the floor or floors that resident can send guests to.")}
      {card("users", "Remove residents any time", "When someone moves out, the estate team removes them from the app.")}
    </div>
    <div class="phones phones--pair">{mock_phone("join", "Resident app: Join your building, scanning the joining QR code held at the concierge desk")}</div>
  </div>
</div></section>

<section class="section"><div class="wrap">
  <div class="section__head"><p class="eyebrow">2 · Guests and deliveries</p><h2>Guest QR passes and delivery PINs, in a few taps</h2>
  <p class="lede">Once approved, residents create passes for their own floor only, and see and cancel every one from the app.</p></div>
  <div class="grid grid--3">
    {card("calendar", "Guest QR passes", "Name the guest and choose when the pass is valid: a single evening or up to several days. Single use or multi-use for cleaners, carers and regular visitors.")}
    {card("bell", "Delivery PINs", "A short-lived PIN for a food or parcel courier, pasted into the delivery app&rsquo;s note. The rider types it on the lift reader or screen.")}
    {card("refresh", "Cancel any time", "Every pass and PIN is listed in the app, and cancelling one stops it working straight away. Residents can be notified when a pass is used.")}
  </div>
  <div class="phones" style="margin-top:40px">{app_shot("access-guests", "Avantgarde Place app: guests and deliveries list with New guest code and two upcoming guest passes", cap="All passes in one list")}{app_shot("guest-pass", "Avantgarde Place app: guest code with QR code, Add to Apple Wallet, Send to your guest and Cancel code", cap="A guest pass")}{app_shot("delivery-pin", "Avantgarde Place app: delivery code for a courier with PIN 356-213, Send to the driver and Cancel code", cap="A delivery PIN")}</div>
  <p class="fig-note">Avantgarde Place, a custom-branded estate app. Demo account; names are examples.</p>
</div></section>

<section class="section section--paper"><div class="wrap">
  <div class="split">
    <div>
      <p class="eyebrow">3 · Sharing</p>
      <h2>Send by iMessage, WhatsApp or email. Keep it in a wallet.</h2>
      <p>Residents tap Send and choose iMessage, WhatsApp, email or any other messaging app on their phone. The guest gets a link to their pass with its QR code and the times it is valid.</p>
      <ul class="checks">
        <li><strong>Apple Wallet and Google Wallet:</strong> guests add the pass to their phone&rsquo;s wallet in one tap, so it is ready at the lift without searching through messages.</li>
        <li><strong>No app for guests:</strong> visitors and riders never need to download anything.</li>
        <li><strong>Always up to date:</strong> if the resident cancels, the pass stops working, wherever the guest has saved it.</li>
      </ul>
    </div>
    <div class="phones phones--pair">{mock_phone("share", "Resident app: sending a guest pass by Messages, WhatsApp or Mail")}{mock_phone("guest", "The guest's lift pass with QR code and Add to Apple Wallet and Add to Google Wallet buttons")}</div>
  </div>
</div></section>

<section class="section"><div class="wrap">
  <div class="section__head"><p class="eyebrow">4 · In the lift</p><h2>Works with the Lift Reader and LiftLine screens</h2>
  <p class="lede">Guests hold the QR code up to the <a href="/lift-qr-reader">LiftLine Lift Reader</a> or a <a href="/lift-visitor-access">LiftLine screen</a>, or type their PIN, and the lift enables that one floor. Every use is logged for the estate manager.</p></div>
  <div class="split">
    {reader_img("reader-phone", "A guest pass on a phone next to the LiftLine Lift Reader in a lift")}
    <div class="grid" style="gap:16px">
      {card("lock", "Their floor only", "A pass enables only the floor its resident is allowed to send guests to, within the times they set.")}
      {card("list", "Audit trail", "Every scan and PIN, with the lift and time, in the LiftLine console.")}
      {card("shield", "Safety circuits untouched", "LiftLine only enables a floor call. Fire service and emergency operation work as before.")}
    </div>
  </div>
</div></section>

<section class="section section--paper" id="example"><div class="wrap">
  <div class="section__head"><p class="eyebrow">Example: Avantgarde Place</p><h2>A custom-branded estate app</h2>
  <p class="lede">The resident app is available as LiftLine, or custom-branded for your development. Avantgarde Place in Shoreditch has its own residents&rsquo; app, in the estate&rsquo;s name and style, with lift access alongside everything else about living there.</p></div>
  <div class="grid grid--3">
    {card("bell", "Living at the estate", "Building notices, answers to common questions, appliance manuals and emergency information, with who to contact.")}
    {card("mail", "Concierge chat", "Message the concierge desk, send photos and documents, see when a message has been read, and get replies as notifications.")}
    {card("users", "Resident ID", "An optional Resident ID with a photo, which makes concierge services such as parcels and help with access easier.")}
    {card("train", "Local departures", "Live trains and buses from the stops on the doorstep, plus Tube line status.")}
    {card("check", "Facilities", "The facilities each account includes, such as the residents&rsquo; gym.")}
    {card("lock", "Access for residents and guests", "Guest passes for the times the resident chooses, one-hour delivery PINs, notifications when a pass is used, and the estate team confirming each registration.")}
  </div>
  <div class="phones" style="margin-top:40px">{app_shot("concierge", "Avantgarde Place app: concierge chat with messages and read ticks", cap="Concierge chat")}{app_shot("resident-id", "Avantgarde Place app: Resident ID for a demo resident with photo initials, gym access and QR code", cap="Resident ID")}{app_shot("info", "Avantgarde Place app: Living at Avantgarde with noticeboard, FAQs, appliance manuals, emergency information and contacts", cap="Building information")}{app_shot("departures", "Avantgarde Place app: live train departures from Shoreditch High Street", cap="Local departures")}</div>
  <p class="fig-note">Screens from the Avantgarde Place app. Demo account; names and messages are examples.</p>
</div></section>
{faq_html}
{cta("A resident app for your development", "Book a demo and we will show you the resident app, as LiftLine or in your own brand, with a guest pass and a delivery PIN working in the lift.", topic="Resident app")}
"""
pages.append((page(P, "Resident app for lift access: guest QR passes, delivery PINs, Wallet | LiftLine",
                   "A resident app for your estate, as LiftLine or custom-branded: concierge-held joining code, estate approval, guest QR passes and delivery PINs shared by iMessage, WhatsApp or email, Apple Wallet and Google Wallet.",
                   body, [bc_ld, faq_ld, service_ld(P, "LiftLine resident app", "A resident app, as LiftLine or custom-branded for a development, in which estate-approved residents create guest QR passes and delivery PINs for their floor, shared by message and saved to Apple Wallet or Google Wallet, read by the LiftLine Lift Reader or LiftLine screen.", "Lift access control")]), "0.9", "monthly"))

# ═══════════════════════════════ FEATURES INDEX ═══════════════════════════════
P = "/features"
bc_html, bc_ld = breadcrumbs([("/", "Home"), (P, "All features")])
body = f'''{bc_html}
<section class="hero hero--pillar"><div class="wrap narrow">
  <p class="eyebrow">Features</p>
  <h1>Every LiftLine feature</h1>
  <p class="hero__sub">A complete list of what LiftLine does today, grouped by what it is for. Each item links to a page with the detail.</p>
</div></section>
<section class="section section--tight"><div class="wrap">
  <h2>Information and notices</h2>
  <div class="grid grid--3" style="margin-bottom:56px">
    {card("news", "News and ticker", "Lead story with picture, latest headlines, and a scrolling news ticker on every screen.", ("/digital-information-screen", "Information screen"))}
    {card("weather", "Weather", "Current conditions, rain over the next hours and a seven-day forecast for the building's location.", ("/digital-information-screen", "Information screen"))}
    {card("train", "Line status", "Underground, Overground, Elizabeth line and DLR status, disruptions first.", ("/digital-information-screen", "Information screen"))}
    {card("clock", "Live departures", "Next trains from the nearest station with platforms and calling points, every 30 seconds.", ("/digital-information-screen", "Information screen"))}
    {card("bus", "Bus departures", "Live departures from bus stops chosen on a map.", ("/digital-information-screen", "Information screen"))}
    {card("bell", "Building notices", "Pictures, categories, red Important notices, schedules and per-lift targeting.", ("/features/notices", "Notices"))}
  </div>
  <h2>Advertising</h2>
  <div class="grid grid--3" style="margin-bottom:56px">
    {card("image", "Full-screen adverts", "Image adverts that fill the screen for their turn, one per rotation. Revenue share with LiftLine, or sell the space yourself and keep it all.", ("/lift-advertising-screens", "Advertising"))}
    {card("calendar", "Scheduling", "Start and end dates for every advert.", ("/lift-advertising-screens", "Advertising"))}
    {card("target", "Per-lift targeting", "All lifts or chosen lifts on the estate.", ("/lift-advertising-screens", "Advertising"))}
  </div>
  <h2>Emergency and safety</h2>
  <div class="grid grid--3" style="margin-bottom:56px">
    {card("phone", "Two-way emergency intercom", "Voice call over the internet to your number, with a backup number.", ("/lift-emergency-intercom", "Emergency intercom"), red=True)}
    {card("voice", "Spoken guidance", "Spoken instructions on press and on confirm.", ("/lift-emergency-intercom", "Emergency intercom"), red=True)}
    {card("shield", "False-alarm protection", "Confirm by tap or 5-second hold; unconfirmed presses cancel after 20 s.", ("/lift-emergency-intercom", "Emergency intercom"), red=True)}
    {card("mail", "Urgent email alerts", "High-priority email with building, lift, time and photos.", ("/lift-emergency-intercom", "Emergency intercom"), red=True)}
    {card("camera", "Press photos", "Three stills from the front camera on every press; deleted after 90 days.", ("/lift-emergency-intercom", "Emergency intercom"), red=True)}
    {card("button", "Lift alarm button link", "The LiftLine alarm box connects the lift's own alarm button; hold 5 s to call.", ("/features/alarm-button", "Alarm button link"), red=True)}
  </div>
  <h2>Visitor access</h2>
  <div class="grid grid--3" style="margin-bottom:56px">
    {card("lock", "Guest passes and delivery PINs", "Residents send guests a QR code or PIN for their floor, valid for the times they choose; short-term PINs for delivery riders.", ("/lift-visitor-access", "Visitor access"))}
    {card("camera", "LiftLine Lift Reader", "A compact QR and PIN reader for the lift car, for estates that only want access control.", ("/lift-qr-reader", "Lift Reader"))}
    {card("users", "Resident app", "As LiftLine or custom-branded: concierge-held joining code, estate approval, sharing by message, Apple Wallet and Google Wallet.", ("/resident-app", "Resident app"))}
  </div>
  <h2>Music</h2>
  <div class="grid grid--3" style="margin-bottom:56px">
    {card("music", "Background radio", "A station per estate from a centrally managed list, with volume, hours and days.", ("/features/music", "Background music"))}
    {card("speaker", "Stops for emergencies", "Music stops the instant the emergency button is pressed.", ("/features/music", "Background music"))}
    {card("tablet", "Per-screen override", "Switch music on or off for individual screens.", ("/features/music", "Background music"))}
  </div>
  <h2>Optional extras</h2>
  <div class="grid grid--3" style="margin-bottom:56px">
    {card("wifi", "Lift Wi-Fi", "Wi-Fi coverage in the lift car and communal areas, as part of the installation.", ("/features/hardware", "Hardware"))}
    {card("camera", "Lift CCTV", "An in-lift CCTV camera, fitted alongside the screen.", ("/features/hardware", "Hardware"))}
    {card("bell", "Lift signage", "Customised signage on request, such as emergency-button and camera notices.", ("/lift-emergency-intercom", "Emergency intercom"))}
  </div>
  <h2>Management and hardware</h2>
  <div class="grid grid--3">
    {card("console", "Web console", "Organisations, estates, lifts, screens, notices, adverts, emergency and music settings.", ("/features/console", "The console"))}
    {card("users", "Tenancy and roles", "Each organisation sees only its own buildings. Organisation admins and estate managers.", ("/features/console", "The console"))}
    {card("list", "Audit log", "Every emergency press, confirmation and call outcome, with photo counts.", ("/features/console", "The console"))}
    {card("refresh", "Cloud-controlled screen order", "Screen sequence and timings set centrally; no app update needed.", ("/features/console", "The console"))}
    {card("signal", "Device health", "Online status, app version, volume, microphone and camera warnings, alarm box status.", ("/features/console", "The console"))}
    {card("lock", "Remote pairing", "Screens show a code; pair them from the console without touching the screen.", ("/features/hardware", "Hardware"))}
    {card("tablet", "Managed kiosk screens", "Centrally managed and locked to LiftLine, portrait, always on.", ("/features/hardware", "Hardware"))}
    {card("totem", "Lobby totems", "Large portrait screens for lobbies and receptions.", ("/features/hardware", "Hardware"))}
    {card("wifi", "Offline resilience", "Last good screen kept; clean offline card; automatic recovery; offline alerts.", ("/features/hardware", "Hardware"))}
  </div>
</div></section>
{cta()}
'''
pages.append((page(P, "All LiftLine features | Lift screens, intercom and music",
                   "The full list of LiftLine features: information screens, building notices, lift advertising, emergency intercom, alarm button link, background music, web console and managed hardware.",
                   body, [bc_ld, {"@type": "ItemList", "name": "LiftLine features", "itemListElement": [
                       {"@type": "ListItem", "position": i + 1, "url": SITE + u} for i, u in enumerate([
                           "/digital-information-screen", "/lift-advertising-screens", "/lift-emergency-intercom", "/features/notices",
                           "/features/music", "/features/alarm-button", "/features/console", "/features/hardware"])]}]), "0.8", "monthly"))


def feature_page(slug, crumb, title, desc, h1, eyebrow, sub, media, sections, faq_keys, topic=""):
    P = f"/features/{slug}"
    bc_html, bc_ld = breadcrumbs([("/", "Home"), ("/features", "Features"), (P, crumb)])
    fh, fl = faq_block(faq_keys)
    body = f'''{bc_html}
<section class="hero hero--pillar"><div class="wrap hero__grid">
  <div><p class="eyebrow">{eyebrow}</p><h1>{h1}</h1><p class="hero__sub">{sub}</p>
  <div class="btn-row"><a class="btn btn--primary" href="/contact" data-enquiry{f' data-topic="{topic}"' if topic else ""}>Book a demo</a><a class="btn btn--ghost" href="/features">All features</a></div></div>
  <div class="hero__media">{media}</div>
</div></section>
{sections}
{fh}
{cta()}
'''
    pages.append((page(P, title, desc, body, [bc_ld, fl]), "0.7", "monthly"))


# ── Notices
feature_page("notices", "Building notices", "Digital building notices for lifts | LiftLine",
    "Post building notices to every lift from your desk: pictures, categories, red Important notices, start and end dates and per-lift targeting. Live on LiftLine screens within minutes.",
    "Building notices that reach every resident", "Feature · Building notices",
    "Write a notice in the console, add a picture, choose when it runs and which lifts show it. It appears on the screens within minutes and comes down on its own when it ends.",
    device("notice-maint", "LiftLine building notice announcing scheduled hot water maintenance", eager=True),
    f'''<section class="section section--paper"><div class="wrap">
  <div class="grid grid--3">
    {card("bell", "Categories", "Important, Estate Manager, Building Works, Safety, Community or Other, shown as a label above the title. Important notices have a red heading so they stand out.")}
    {card("image", "Pictures inside the notice", "Add pictures in the text at five sizes, from small to full width. A picture-only notice, such as a poster or a Wi-Fi QR code, fills the screen.")}
    {card("calendar", "Start and end dates", "Schedule notices ahead of time. They appear on the start date and disappear after the end date, with the year shown so long-running notices are clear.")}
    {card("target", "Per-lift targeting", "Show a notice in every lift, or only in the lifts it concerns, such as the lift being serviced.")}
    {card("refresh", "Live within minutes", "Screens check for new notices every two minutes and preload pictures, so a notice never appears half-loaded.")}
    {card("list", "Notices take turns", "One notice plays between each information screen, and the notices on an estate rotate so none hogs the screen.")}
  </div>
</div></section>''', ["notice_speed", "notice_target", "info", "console"])

# ── Music
feature_page("music", "Background music", "Background music for lifts, controlled centrally | LiftLine",
    "Play radio in your lifts from a centrally managed list of UK stations, with volume, hours and days per estate. Stops the instant the emergency button is pressed.",
    "Background music in the lift, controlled centrally", "Feature · Background music",
    "Switch on a radio station for an estate's lift screens from the console. Choose the station, volume, hours and days; switch individual screens on or off. The music stops the moment someone presses the emergency button.",
    RADIO,
    f'''<section class="section section--paper"><div class="wrap">
  <div class="grid grid--3">
    {card("music", "Stations chosen centrally", "Pick from a list of popular UK radio stations that LiftLine maintains. New stations are added centrally, with no app update.")}
    {card("speaker", "Volume, hours and days", "Set the music volume, the hours it plays (for example 07:00 to 22:00) and the days of the week. Off outside those hours.")}
    {card("tablet", "Per-screen control", "Each screen follows the estate setting, or can be switched on or off individually.")}
    {card("shield", "Stops for an emergency", "The instant the emergency button or alarm button is pressed, the music stops so the spoken guidance and call are clear. It resumes a few seconds after the emergency ends.")}
    {card("refresh", "Keeps itself playing", "If a stream drops, the screen reconnects by itself with sensible back-off, and keeps its schedule even if the internet is briefly lost.")}
    {card("totem", "Lobbies too", "Lobby totems can play the estate's music as well as the lift screens.")}
  </div>
  <div class="callout"><strong>Music licensing</strong><p>Playing radio in communal areas such as lifts and lobbies normally needs the building to hold TheMusicLicence from PPL PRS. Music is off by default; please check the building has a licence before switching it on.</p></div>
</div></section>''', ["music", "music_licence", "spoken"], topic="Background music")

# ── Alarm button
feature_page("alarm-button", "Lift alarm button link", "Connect the lift alarm button to LiftLine | Alarm box",
    "The LiftLine alarm box links the lift's own alarm button to the LiftLine screen: press to start the emergency flow, hold five seconds to call. Health monitored, with offline alerts.",
    "Connect the lift's own alarm button to LiftLine", "Feature · Alarm button link",
    "Passengers reach for the alarm button they already know. The LiftLine alarm box connects that button to the lift's LiftLine screen, so a press starts the same emergency flow as the on-screen button.",
    EC_CONFIRM,
    f'''<section class="section section--paper"><div class="wrap split">
  <div>
    <h2>How the alarm box works</h2>
    <ol class="flow">
      <li><span class="flow__n">1</span><div><h3>Wired by your lift contractor</h3><p>The alarm box's input is connected to the contact of the lift's alarm button.</p></div></li>
      <li><span class="flow__n">2</span><div><h3>Paired to the lift's screen</h3><p>The box links to that lift's LiftLine screen over an encrypted Bluetooth connection, using a passkey printed on the box.</p></div></li>
      <li class="is-red"><span class="flow__n">3</span><div><h3>Press to start</h3><p>A press starts the emergency flow on the screen: spoken instruction, red confirm screen and press photos.</p></div></li>
      <li class="is-red"><span class="flow__n">4</span><div><h3>Hold five seconds to call</h3><p>Holding the alarm button for five seconds confirms straight away and the call is placed.</p></div></li>
    </ol>
  </div>
  <div class="grid" style="gap:16px">
    {card("signal", "Health monitored", "The box sends a heartbeat every five seconds. The screen reports its status, and LiftLine is alerted by email if a box goes offline, and again when it recovers.")}
    {card("console", "Status in the console", "Each screen's alarm box shows as connected, degraded or offline in the console, with the reason.")}
    {card("eye-off", "Hide the on-screen button", "Where an alarm box is fitted, an estate can hide the on-screen button. If the box is ever not connected, the on-screen button comes back automatically.")}
  </div>
</div></section>''', ["alarm_button", "how_call", "internet"], topic="Alarm button link")

# ── Console
feature_page("console", "Management console", "LiftLine console: manage every estate, lift and screen",
    "The LiftLine web console manages organisations, estates, lifts and screens: notices, adverts, transport and weather, emergency and music settings, device health, roles and an audit log.",
    "One console for every estate, lift and screen", "Feature · Management console",
    "Everything about LiftLine is set in the web console at app.myliftline.com, from any computer. Changes reach the screens within minutes, without touching them.",
    console_mock([
        ("Riverside Court · Lift A", "Lift screen · last seen 1 min ago · alarm box connected", '<span class="pill pill--ok">ONLINE</span>'),
        ("Riverside Court · Lift B", "Lift screen · volume low", '<span class="pill pill--warn">CHECK</span>'),
        ("Kingsway House · Lift 1", "Lift screen · camera blocked", '<span class="pill pill--warn">CHECK</span>'),
        ("Kingsway House · Lobby", "Lobby totem · last seen 4 min ago", '<span class="pill pill--ok">ONLINE</span>'),
        ("Pair a display", "Type the code shown on the screen", '<span class="btn btn--primary btn--sm">Pair</span>'),
    ]),
    f'''<section class="section section--paper"><div class="wrap">
  <div class="grid grid--3">
    {card("users", "Organisations and roles", "Organisations hold estates; estates hold lifts and screens. Each organisation sees only its own buildings. Users are organisation admins or estate managers.")}
    {card("bell", "Notices and adverts", "Write notices with pictures and schedule adverts, per estate and per lift.")}
    {card("train", "Location and transport", "Set the weather location and bus stops on a map, and search for the nearest station.")}
    {card("refresh", "Screen order and timing", "How long each screen stays up, and the order screens play in, are set in the cloud. A bad change falls back safely instead of blanking a screen.")}
    {card("phone", "Emergency settings", "Main and backup numbers, contact name, alert emails, test mode and whether the on-screen button is shown.")}
    {card("music", "Music settings", "Station, volume, hours and days per estate, and per-screen overrides.")}
    {card("signal", "Device health", "Online and offline counts, last seen, app version, low volume, blocked microphone or camera, alarm box status.")}
    {card("list", "Audit log", "Every emergency press, confirmation, cancellation and call outcome, and changes to emergency and music settings.")}
    {card("lock", "Pair a display", "Claim a new screen by typing the code it shows; it picks up its building within seconds.")}
  </div>
</div></section>''', ["console", "multi"])

# ── Hardware
feature_page("hardware", "Screens and hardware", "LiftLine screens and hardware: lift screens and lobby totems",
    "LiftLine runs on wall-mounted portrait screens in the lift car, centrally managed and locked to LiftLine, and on large portrait totems in lobbies. Remote pairing, connectivity survey and offline resilience.",
    "Screens built for a lift car and a lobby", "Feature · Screens and hardware",
    "In the lift, a wall-mounted portrait screen. In the lobby, a large portrait digital totem. Both show the same estate content, both pair remotely, and both recover by themselves when the connection drops.",
    device("departures", "LiftLine departures screen on a portrait lift screen", eager=True),
    f'''<section class="section section--paper"><div class="wrap">
  <div class="grid grid--3">
    {card("tablet", "Lift screen", "A portrait screen, wall-mounted in the lift car and always on. Its microphone, speaker and front camera are used by the emergency intercom.")}
    {card("lock", "Locked to LiftLine", "Screens are centrally managed and locked to LiftLine, so passengers cannot leave it or change settings.")}
    {card("totem", "Lobby totem", "Large portrait digital totems (for example 43 or 55 inch) in lobbies and receptions. The standard totem is not a touchscreen and has no emergency call.")}
    {card("signal", "Remote pairing", "A new screen shows a six-character code. A manager types it into the console; nothing is typed on the screen itself, which matters when it is high on a lobby wall.")}
    {card("wifi", "Offline resilience", "The last good content stays up; after three failed attempts a clean &quot;We will be back soon&quot; card appears; the screen recovers on its own.")}
    {card("shield", "Monitored", "Screens report in regularly. LiftLine is alerted when a screen stops reporting, and the console flags low volume or blocked microphone and camera.")}
  </div>
  <div class="callout"><strong>Optional extras: lift Wi-Fi, CCTV and signage</strong><p>As optional extras of the LiftLine solution we can bring Wi-Fi coverage into the lift car and communal areas, fit an in-lift CCTV camera, and supply customised lift signage such as emergency-button and camera notices. Ask us when you book a demo.</p></div>
  <div class="grid grid--2" style="margin-top:20px">{photo_slot("Wall-mounted LiftLine screen in a real lift car")}</div>
  <div class="split" style="margin-top:36px"><div><h3 style="font-size:1.4rem">Standalone reception totem</h3><p>The lobby totem also works on its own: a freestanding portrait screen for the reception of a residential or office building, with no lift screens needed. It shows the same news, weather, transport, notices and adverts, plays the lobby\'s background music, and is managed from the same console.</p><div class="btn-row"><a class="btn btn--primary" href="/contact" data-enquiry data-topic="Lobby totem">Ask about a reception totem</a></div></div>{TOTEM_IMG}</div>
  <div class="split split--rev" style="margin-top:36px"><div><h3 style="font-size:1.4rem">LiftLine Lift Reader</h3><p>For lifts that only need access control, the LiftLine Lift Reader is a compact QR code and PIN reader (76 x 143 mm) with a 2.8-inch touch screen, a live camera picture and a status light. One hidden network cable powers and connects it, it fits a standard UK single back box, and it comes in satin black or warm white. It reads the same guest passes and delivery PINs as the LiftLine screen.</p><div class="btn-row"><a class="btn btn--primary" href="/lift-qr-reader">The Lift Reader</a></div></div>{reader_img("reader-white-sq", "The LiftLine Lift Reader in warm white, showing Welcome, Floor 18 available")}</div>
</div></section>''', ["hardware", "install", "offline", "totem", "extras"])

# ═══════════════════════════════ FAQ ═══════════════════════════════
P = "/faq"
bc_html, bc_ld = breadcrumbs([("/", "Home"), (P, "FAQ")])
groups = [
    ("About LiftLine", ["what", "who", "cost", "install", "hardware", "totem", "extras"]),
    ("Emergency intercom", ["no_sim", "switchoff", "how_call", "monitored", "who_answers", "false", "spoken", "internet", "recorded", "photos", "signage", "alarm_button", "test_mode"]),
    ("Information and notices", ["info", "outside_london", "notice_speed", "notice_target", "offline"]),
    ("Advertising", ["ads_income", "ads_how", "ads_tracking"]),
    ("Visitor access, Lift Reader and resident app", ["va_problem", "va_what", "va_estate", "va_delivery", "va_existing", "va_control", "va_unit", "rd_what", "rd_vs_screen", "rd_install", "rd_finish", "app_what", "app_enrol", "app_share", "app_brand"]),
    ("Music", ["music", "music_licence"]),
    ("Console and set-up", ["console", "multi"]),
]
allk = [k for _, ks in groups for k in ks]
inner = ""
for g, ks in groups:
    inner += f'<h2 class="faq__group">{g}</h2><div class="faq">' + "".join(
        f'<details><summary>{FAQ[k][0]}</summary><div class="faq__a"><p>{FAQ[k][1]}</p></div></details>' for k in ks) + "</div>"
faq_ld = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": FAQ[k][0], "acceptedAnswer": {"@type": "Answer", "text": FAQ[k][1]}} for k in allk]}
body = f'''{bc_html}
<section class="hero hero--pillar"><div class="wrap narrow"><p class="eyebrow">FAQ</p><h1>LiftLine questions and answers</h1>
<p class="hero__sub">Straight answers about LiftLine's information screens, advertising, emergency intercom, visitor access, music and set-up.</p></div></section>
<section class="section section--tight"><div class="wrap narrow">{inner}</div></section>
{cta()}
'''
pages.append((page(P, "LiftLine FAQ: lift screens, emergency intercom and more",
                   "Answers about LiftLine: what it is, how the lift emergency intercom works, false-alarm protection, information screens, advertising, music, installation and pricing.",
                   body, [bc_ld, faq_ld]), "0.8", "monthly"))

# ═══════════════════════════════ CONTACT ═══════════════════════════════
P = "/contact"
bc_html, bc_ld = breadcrumbs([("/", "Home"), (P, "Contact")])
body = f'''{bc_html}
<section class="hero hero--pillar"><div class="wrap hero__grid" style="align-items:start">
  <div><p class="eyebrow">Contact</p><h1>Book a LiftLine demo</h1>
  <p class="hero__sub">Tell us about your building. We will arrange a 20-minute demo of the screens, the console and the emergency call, and talk through installation for your lifts.</p>
  <p><strong>Pricing available on request.</strong></p>
  <ul class="checks"><li>Email <a href="mailto:{EMAIL}">{EMAIL}</a></li><li>Call <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></li><li>Already a customer? <a href="{CONSOLE}" rel="noopener">Sign in to the console</a> or see <a href="/support">support</a>.</li></ul>
  <p class="muted small" style="margin-top:24px">LiftLine is a trading name of Thinking Fish Ltd, 4.01 The Tea Building, 56 Shoreditch High Street, London E1 6JJ.</p></div>
  <div class="panel">{enquiry_form("c")}</div>
</div></section>
'''
pages.append((page(P, "Contact LiftLine | Book a demo",
                   "Book a 20-minute LiftLine demo for your building: live lift screens, advertising, the emergency intercom and the console. Email hello@myliftline.com or call 020 7100 2222.",
                   body, [bc_ld, {"@type": "ContactPage", "url": SITE + P, "name": "Contact LiftLine", "about": {"@id": f"{SITE}/#org"}}]), "0.6", "yearly"))

# ═══════════════════════════════ SUPPORT ═══════════════════════════════
P = "/support"
bc_html, bc_ld = breadcrumbs([("/", "Home"), (P, "Support")])
body = f'''{bc_html}
<section class="section section--tight"><div class="wrap narrow prose">
<h1>Support</h1>
<p class="lede">LiftLine is provided by Thinking Fish Ltd, London.</p>
<h2>Get in touch</h2>
<p>Email <a href="mailto:{EMAIL}">{EMAIL}</a> or call <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>. We answer emails within one working day. If a screen in a live building is down, say so in the subject line and we will pick it up first.</p>
<h2>Linking a screen to your building</h2>
<p>LiftLine needs a subscription for your building before a screen can show anything. Once you have one:</p>
<ol><li>Switch on the LiftLine screen. It shows a six-character code.</li>
<li>On any computer, sign in to <a href="{CONSOLE}" rel="noopener">app.myliftline.com</a>.</li>
<li>Go to <strong>Pair a display</strong> and type in the code.</li></ol>
<p>The screen picks up its building within a few seconds and starts showing your content. Nothing is typed at the screen itself.</p>
<h2>If a screen goes blank or says "We will be back soon"</h2>
<p>That card means the screen cannot reach the internet. It appears only after three failed attempts, and the screen recovers on its own as soon as the connection comes back; there is nothing to press. If it persists, check the building's internet connection first, then email us with the building name and which lift it is.</p>
<h2>Changing what is on the screen</h2>
<p>Everything is edited at <a href="{CONSOLE}" rel="noopener">app.myliftline.com</a>: notices, adverts, the weather location, which station and bus stops to show, how long each screen stays up, emergency call settings and background music. Changes reach a running display within a few minutes; you do not need to touch the screen.</p>
<h2>The emergency button</h2>
<p>If your estate uses the emergency intercom, the screen's microphone, speaker and front camera must be allowed. The console warns you on the Devices page if a screen's volume is low or its microphone or camera is blocked. To test without alarming anyone, ask us to put the estate in test mode.</p>
<h2>Privacy</h2>
<p>The screens collect no data about the people who travel in the lift during normal use. The microphone is used only during an emergency call, and the front camera only to take three still photos when the emergency button is pressed. The full notice is at <a href="/privacy">myliftline.com/privacy</a>.</p>
</div></section>
'''
pages.append((page(P, "LiftLine support: pairing, offline screens and settings",
                   "LiftLine support: how to pair a screen to your building, what to do if a display says We will be back soon, how to change content, and the emergency button.",
                   body, [bc_ld]), "0.4", "yearly"))

# ═══════════════════════════════ PRIVACY ═══════════════════════════════
P = "/privacy"
bc_html, bc_ld = breadcrumbs([("/", "Home"), (P, "Privacy")])
body = f'''{bc_html}
<section class="section section--tight"><div class="wrap narrow prose">
<h1>Privacy notice</h1>
<p class="muted">Updated 29 November 2026</p>
<p>LiftLine is provided by Thinking Fish Ltd, registered in England &amp; Wales (company number 03637036), registered office 4.01 The Tea Building, 56 Shoreditch High Street, London E1 6JJ.</p>
<h2>What we collect</h2>
<ul>
<li><strong>Console users:</strong> name, work email, role, and the estates you are assigned to. Held in the UK (AWS eu-west-2, London).</li>
<li><strong>Screens:</strong> serial number, model, app version, last-seen time, and technical status (volume, whether the microphone and camera are allowed, alarm box status). Held in the UK.</li>
<li><strong>Contact form submissions:</strong> name, email, phone, building and the message you send us. Forwarded to our internal messaging and not stored long-term on this site.</li>
</ul>
<h2>People who travel in the lift</h2>
<ul>
<li><strong>Normal use:</strong> the screen does not capture audio, video or any data about passengers.</li>
<li><strong>When the emergency button is pressed</strong> (on the screen or the lift's alarm button): the front camera takes three still photos. They are sent with the urgent alert email to the estate's chosen contacts and stored by us for 90 days, then deleted automatically. We record the time of the press, whether it was confirmed and how any call ended. We can provide customised lift signage telling passengers that the camera takes photos when the emergency button is pressed.</li>
<li><strong>During an emergency call:</strong> the microphone and speaker carry the live call to the estate's chosen phone number. Calls are not recorded.</li>
</ul>
<h2>Your own screen (the free app)</h2>
<ul>
<li><strong>No account, no location permission:</strong> you type your place and the app finds it with Apple's map search. The app never reads your device's location.</li>
<li><strong>Kept on your device:</strong> your places, the stations and bus stops you choose, and your screen choices are stored only on your device. "Remove my set-up" in Settings, or deleting the app, erases them.</li>
<li><strong>What reaches us:</strong> to show the weather we receive an approximate location for your place, rounded to about a kilometre, and the station and bus stop codes you chose, to fetch their live departures. These are not linked to you or your device, and are kept only as a short-lived cache (about an hour for weather, a minute for departures).</li>
<li><strong>Transport for London:</strong> while you set up, the app asks TfL's public service which stations and stops are near your place.</li>
</ul>
<h2 id="cookies">Cookies and advertising measurement</h2>
<ul>
<li><strong>Only after you agree:</strong> this website sets no advertising or analytics cookies unless you choose Accept in the cookie banner. If you choose Reject, or make no choice, none are set.</li>
<li><strong>What they are for:</strong> if you accept, we use Google Ads conversion measurement (Google Ireland Ltd) to see whether our adverts led to a visit and an enquiry, such as sending the contact form or tapping our phone number or email address. We do not use them to build profiles of you.</li>
<li><strong>Remembering your choice:</strong> your Accept or Reject choice is stored in your browser for about six months, so the banner does not ask again on every page.</li>
<li><strong>Changing your mind:</strong> use <strong>Cookie settings</strong> at the bottom of any page to change your choice at any time. You can also clear cookies and site data in your browser.</li>
<li><strong>Website statistics:</strong> we use Cloudflare Web Analytics to count page views. It sets no cookies, does not track you across sites and collects only anonymous page-view statistics, so it runs whatever you choose in the banner.</li>
<li><strong>The screens in the lift</strong> do not use cookies or advertising trackers.</li>
</ul>
<h2>What we don't do</h2>
<ul>
<li>We don't sell, rent or trade personal data.</li>
<li>We don't use advertising trackers or analytics on the screens, and on this site only with your consent (see above).</li>
<li>We don't share resident data with advertisers. Adverts are images scheduled in the console.</li>
</ul>
<h2>Your rights</h2>
<p>You can request a copy of any personal data we hold about you, or ask us to delete it, by emailing <a href="mailto:{EMAIL}">{EMAIL}</a>. We respond within 30 days as required by UK GDPR.</p>
<h2>Contact</h2>
<p>Data controller: Thinking Fish Ltd. Reach us at <a href="mailto:{EMAIL}">{EMAIL}</a> or {PHONE_DISPLAY}.</p>
</div></section>
'''
pages.append((page(P, "Privacy notice | LiftLine",
                   "How LiftLine (Thinking Fish Ltd) handles personal data: console users, screens, emergency press photos and calls, the free personal app, and your UK GDPR rights.",
                   body, [bc_ld]), "0.3", "yearly"))

# ═══════════════════════════════ 404 ═══════════════════════════════
page("/404", "Page not found | LiftLine", "That page does not exist on myliftline.com.",
     f'''<section class="section"><div class="wrap narrow"><p class="eyebrow">404</p><h1>That page doesn't exist.</h1>
<p class="lede">It may have moved. These are the most useful places to start:</p>
<ul class="checks"><li><a href="/digital-information-screen">Digital information screen</a></li><li><a href="/lift-advertising-screens">Lift advertising</a></li><li><a href="/lift-emergency-intercom">Emergency intercom</a></li><li><a href="/features">All features</a></li></ul>
<div class="btn-row"><a class="btn btn--primary" href="/">Back to home</a></div></div></section>''',
     out="404.html", noindex=True)


# ═══════════════════════════════ GUIDES ═══════════════════════════════
import sys as _sys
_sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from guides import GUIDES  # noqa: E402


def faq_pairs_block(pairs, heading="Questions and answers"):
    items = "".join(f'<details><summary>{html.escape(q)}</summary><div class="faq__a"><p>{html.escape(a)}</p></div></details>' for q, a in pairs)
    ld = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]}
    return f'<section class="section section--tight" id="faq"><div class="wrap narrow"><h2>{heading}</h2><div class="faq">{items}</div></div></section>', ld


def _words(h):
    import re as _re
    return len(_re.sub(r"<[^>]+>", " ", h).split())


def nice_date(iso):
    import datetime as _dt
    return _dt.date.fromisoformat(iso).strftime("%-d %B %Y")


for g in GUIDES:
    P = f"/guides/{g['slug']}"
    bc_html, bc_ld = breadcrumbs([("/", "Home"), ("/guides", "Guides"), (P, html.escape(g["h1"]))])
    sections = "".join(f"<h2>{h}</h2>{b}" for h, b in g["sections"])
    words = _words(g["summary"]) + sum(_words(x) for x in g["points"]) + _words(sections) + sum(_words(q) + _words(a) for q, a in g["faq"])
    g["words"] = words
    mins = max(3, round(words / 220))
    fh, fl = faq_pairs_block(g["faq"])
    rel = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in g["related"])
    pub = g.get("published", "2026-11-29"); mod = g.get("modified", pub)
    body = f"""{bc_html}
<article>
<header class="section section--tight"><div class="wrap narrow">
  <p class="eyebrow">Guide</p>
  <h1 class="guide__h1">{html.escape(g["h1"])}</h1>
  <p class="muted small">By LiftLine · Updated <time datetime="{mod}">{nice_date(mod)}</time> · {mins} min read</p>
  <div class="answer"><p class="answer__label">Short answer</p><p>{g["summary"]}</p></div>
  <h2 class="h-small">Key points</h2>
  <ul class="checks">{"".join(f"<li>{x}</li>" for x in g["points"])}</ul>
</div></header>
<div class="section section--tight" style="padding-top:0"><div class="wrap narrow prose guide">{sections}</div></div>
</article>
{fh}
<section class="section section--tight"><div class="wrap narrow">
  <div class="card"><h2 class="h-small" style="margin-bottom:10px">Related</h2><ul>{rel}<li><a href="/guides">All guides</a></li></ul></div>
</div></section>
{cta("Want to see how LiftLine handles this?", "Book a 20-minute demo and we will show you the screens, the console and the emergency intercom, and talk through your buildings.")}
"""
    article_ld = {"@type": "Article", "@id": SITE + P + "#article", "headline": g["h1"], "description": g["description"],
                  "author": {"@type": "Organization", "name": "LiftLine", "url": SITE + "/"}, "publisher": {"@id": f"{SITE}/#org"},
                  "datePublished": pub, "dateModified": mod, "mainEntityOfPage": SITE + P, "inLanguage": "en-GB",
                  "image": f"{SITE}/assets/og/og-default.jpg", "wordCount": words, "isPartOf": {"@id": f"{SITE}/guides#hub"}}
    pages.append((page(P, g["title"] + (" | LiftLine" if len(g["title"]) <= 52 else ""), g["description"], body, [bc_ld, article_ld, fl], og_type="article"), "0.7", "monthly"))

P = "/guides"
bc_html, bc_ld = breadcrumbs([("/", "Home"), (P, "Guides")])
cards = "".join(f'<a class="card guide-card" href="/guides/{g["slug"]}"><h2 class="h-small">{html.escape(g["h1"])}</h2><p>{html.escape(g["description"])}</p><span class="pillar__more">Read the guide &rarr;</span></a>' for g in GUIDES)
body = f"""{bc_html}
<section class="hero hero--pillar"><div class="wrap narrow"><p class="eyebrow">Guides</p><h1>Practical guides for building and estate managers</h1>
<p class="hero__sub">Straight answers to the problems people who run residential buildings ask us about: lift emergency phones and the phone line switch-off, false alarms, resident communication, lift screens, advertising income and background music.</p></div></section>
<section class="section section--tight" style="padding-top:0"><div class="wrap"><div class="grid grid--2">{cards}</div></div></section>
{cta()}
"""
hub_ld = {"@type": "CollectionPage", "@id": f"{SITE}/guides#hub", "name": "LiftLine guides", "url": SITE + P, "about": {"@id": f"{SITE}/#org"},
          "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/guides/{g['slug']}", "name": g["h1"]} for i, g in enumerate(GUIDES)]}}
pages.append((page(P, "Guides for building and estate managers | LiftLine",
                   "Practical guides on lift emergency phones and the analogue switch-off, GSM autodialler signal, false alarms, resident notices, lift screens, lift advertising income and background music.",
                   body, [bc_ld, hub_ld]), "0.8", "weekly"))

# ═══════════════════════════════ sitemap, robots, llms.txt ═══════════════════════════════
urls = "\n".join(
    f"  <url><loc>{SITE}{p}</loc><lastmod>{UPDATED}</lastmod><changefreq>{cf}</changefreq><priority>{pr}</priority></url>"
    for p, pr, cf in pages)
write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "Perplexity-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
           "Google-Extended", "Googlebot", "Applebot", "Applebot-Extended", "Bingbot", "DuckDuckBot"]
write("robots.txt", "# LiftLine: myliftline.com\n# Search engines and AI answer engines are welcome to read the whole site.\n"
      "# Summaries for AI: /llms.txt (short) and /llms-full.txt (full text)\n\n"
      + "".join(f"User-agent: {b}\n" for b in AI_BOTS) + "Allow: /\nDisallow: /alarmbox/flash\n\n"
      "User-agent: *\nAllow: /\nDisallow: /alarmbox/flash\n\n"
      f"Sitemap: {SITE}/sitemap.xml\n")
write(f"{INDEXNOW_KEY}.txt", INDEXNOW_KEY)


def faq_md(keys):
    return "\n".join(f"### {FAQ[k][0]}\n{FAQ[k][1]}\n" for k in keys)


write("llms.txt", f"""# LiftLine

> LiftLine is a connected screen for the lifts of UK residential buildings, made by Thinking Fish Ltd (London, company number 03637036). A wall-mounted portrait screen in the lift car is three things at once: a digital information screen (news, weather, TfL line status and departures, and the building's own notices), advertising space that earns income for the building, and a two-way emergency intercom that calls a nominated phone number over the internet. It is managed from a multi-estate web console at app.myliftline.com.

Audience: building owners and freeholders, managing agents, estate and building managers, and lift maintenance companies in the UK.

## The main products

- [Digital information screen]({SITE}/digital-information-screen): live news with a scrolling ticker, weather with a seven-day forecast, London Underground/Overground/Elizabeth line/DLR status, live train and bus departures, and building notices, in a cloud-controlled rotation.
- [Lift advertising]({SITE}/lift-advertising-screens): full-screen image adverts scheduled per lift with start and end dates, one per rotation, no tracking of residents. Two income models: revenue share (LiftLine sells the advert slots and shares the revenue with the building) or the building sells the space itself and keeps all the revenue.
- [Emergency intercom]({SITE}/lift-emergency-intercom): press the on-screen button (or the lift's own alarm button via the LiftLine alarm box), hear a spoken instruction, confirm by tapping Confirm or holding the button for 5 seconds, and the screen places a two-way voice call over the internet to the estate's main number (backup number if no answer within about 25 seconds). An urgent email with three press photos goes to the alert list. Unconfirmed presses cancel automatically after 20 seconds. Calls are not recorded; photos are deleted after 90 days. Runs over the building's internet connection, so it needs no SIM card, no phone line and no mobile signal in the lift: relevant to the BT/Openreach analogue phone line switch-off (digital switchover) that is pushing buildings towards GSM lift diallers, which often struggle with signal inside lift cars and shafts. Screens and alarm boxes are monitored around the clock: a screen silent for 20 minutes or an alarm box lost for a minute is reported automatically to the LiftLine team.

- [Visitor floor access]({SITE}/lift-visitor-access): residents create visitor passes in the LiftLine app (QR code and PIN, single use or multi-use, valid for chosen times; cancel any time). In an access-controlled lift the visitor scans the QR code at the LiftLine screen's camera (live picture to line it up) or types the PIN, and the lift enables that resident's floor only. Solves the problem of residents having to come down to collect guests, or the concierge walking guests to the lift to present a fob. In some installations the same guest pass gives estate-wide access (entrance doors, internal doors and lift, straight to the apartment) with an in-app and push notification to the resident at each point. Short-term one-trip delivery PINs for food delivery riders (Uber Eats, Deliveroo, Just Eat) and couriers, pasted into the delivery app's note. Works on the LiftLine screen or the LiftLine Lift Reader. Only enables a floor call; never touches safety circuits; fire service operation unaffected; every use logged in the console.
- [LiftLine Lift Reader]({SITE}/lift-qr-reader): a compact QR code and PIN reader for the lift car, the alternative to the full LiftLine screen for estates that only want access control in the lift. 76 x 143 x 38.5 mm, 2.8-inch touch screen, camera with a live picture to line up the QR code, status light, 6-digit PIN entry. One network cable powers and connects it, entering from behind (nothing on the wall surface); wall plate fits a standard UK single back box; no screws visible. Finishes: satin black with gold, or warm white with charcoal face. Enables only the floor the pass allows; every use logged; lift safety circuits untouched. Does not provide information, adverts or the emergency intercom. Pricing available on request.
- [Resident app]({SITE}/resident-app): a resident app for the estate, available as LiftLine or custom-branded for a development (example: Avantgarde Place, Shoreditch). Residents join by scanning a joining QR code normally held by the concierge; the estate team approves each resident and sets their floor, and can remove them. Approved residents create guest QR passes (valid for chosen times, single or multi-use) and short-lived delivery PINs, see and cancel every pass, and share them by iMessage, WhatsApp, email or any messaging app; guests can add passes to Apple Wallet or Google Wallet and need no app. Works with the LiftLine Lift Reader and LiftLine screens.

## Supporting features

- [Building notices]({SITE}/features/notices): categories (Important in red, Estate Manager, Building Works, Safety, Community, Other), inline pictures, start/end dates, per-lift targeting, live within about two minutes.
- [Background music]({SITE}/features/music): a radio station per estate from a centrally managed list of UK stations, with volume, hours and days, per-screen override; stops instantly when the emergency button is pressed. Buildings normally need TheMusicLicence (PPL PRS).
- [Lift alarm button link]({SITE}/features/alarm-button): the LiftLine alarm box connects the lift's alarm button contact to the lift's screen over encrypted Bluetooth; press starts the emergency flow, hold 5 seconds calls; heartbeat every 5 seconds; offline alerts.
- [Management console]({SITE}/features/console): organisations, estates, lifts and screens; tenancy so each organisation sees only its own buildings; roles (organisation admin, estate manager); notices, adverts, transport, weather, emergency and music settings; device health; audit log; remote pairing.
- [Screens and hardware]({SITE}/features/hardware): portrait lift screens, centrally managed and locked to LiftLine; large portrait lobby totems (not touchscreen, no emergency call); connectivity surveyed and provided per building; pairing by on-screen code; offline card and automatic recovery.
- Optional extras: lift Wi-Fi, in-lift CCTV, and customised lift signage on request (for example emergency-button and camera notices).
- Pricing: available on request.

## Questions and answers

{faq_md(["what", "switchoff", "monitored", "how_call", "false", "who_answers", "internet", "recorded", "photos", "signage", "info", "outside_london", "ads_income", "ads_how", "music", "alarm_button", "multi", "extras", "va_what", "rd_what", "rd_vs_screen", "app_what", "app_enrol", "cost"])}
## Guides

{chr(10).join(f"- [{g['h1']}]({SITE}/guides/{g['slug']}): {g['description']}" for g in GUIDES)}

Full text of the key pages and every guide: {SITE}/llms-full.txt

## Contact

- Website: {SITE}/
- Book a demo: {SITE}/contact
- Email: {EMAIL}
- Phone: {PHONE_DISPLAY}
- Full FAQ: {SITE}/faq
""")

# llms-full.txt: plain-text version of the key pages and all guides, from the built HTML.
import re as _re
from html.parser import HTMLParser as _HP


class _Text(_HP):
    SKIP = {"script", "style", "nav", "footer", "svg", "form", "select", "button"}

    def __init__(self):
        super().__init__(); self.out = []; self.skip = 0; self.inmain = False

    def handle_starttag(self, t, a):
        if t == "main": self.inmain = True
        if not self.inmain or t in self.VOID: return
        cls = dict(a).get("class") or ""
        if (t in self.SKIP or self.skip or ("role", "img") in a or any(k == "hidden" for k, _ in a) or ("data-photo-slot", None) in a
                or any(c in cls.split() for c in ("crumbs", "btn-row", "trust", "eyebrow", "pillar__num", "pillar__more", "pillar__media", "cta", "hero__media", "mock", "device", "device-row", "card__link"))):
            self.skip += 1; return
        if t in ("a", "span", "b", "strong", "time"): self.out.append(" ")
        if t in ("h1", "h2", "h3"): self.out.append("\n\n" + "#" * int(t[1]) + " ")
        elif t in ("p", "div", "section", "tr", "details"): self.out.append("\n")
        elif t == "li": self.out.append("\n- ")
        elif t in ("th",): self.out.append("\n")
        elif t == "summary": self.out.append("\nQ: ")

    def handle_endtag(self, t):
        if t == "main": self.inmain = False
        if not self.inmain: return
        if self.skip:
            self._depth_end(t)
            return
        if t == "th" and not self.skip: self.out.append(": ")

    VOID = {"img", "br", "hr", "input", "meta", "link", "source"}

    def _depth_end(self, t):
        # skip counts nested opening tags; void tags never close, so they never count
        self.skip -= 1

    def handle_startendtag(self, t, a):
        pass

    def handle_data(self, d):
        if self.inmain and not self.skip: self.out.append(d)


def page_text(rel):
    pz = _Text(); pz.feed((PUB / rel).read_text())
    txt = _re.sub(r"[ \t]+", " ", "".join(pz.out))
    txt = _re.sub(r"\n\s*\n\s*\n+", "\n\n", txt)
    return "\n".join(l.strip() for l in txt.splitlines()).strip()


full = [f"# LiftLine: full text\n\nPlain-text copy of the main pages and guides on {SITE}, for AI assistants and answer engines. Updated {UPDATED}.\n"]
for path, rel in [("/", "index.html"), ("/digital-information-screen", "digital-information-screen.html"), ("/lift-advertising-screens", "lift-advertising-screens.html"),
                  ("/lift-emergency-intercom", "lift-emergency-intercom.html"), ("/lift-visitor-access", "lift-visitor-access.html"), ("/lift-qr-reader", "lift-qr-reader.html"), ("/resident-app", "resident-app.html"), ("/features/notices", "features/notices.html"), ("/features/music", "features/music.html"),
                  ("/features/alarm-button", "features/alarm-button.html"), ("/features/console", "features/console.html"), ("/features/hardware", "features/hardware.html"),
                  ("/faq", "faq.html")] + [(f"/guides/{g['slug']}", f"guides/{g['slug']}.html") for g in GUIDES]:
    full.append(f"\n\n---\n\nURL: {SITE}{path}\n\n" + page_text(rel))
write("llms-full.txt", "".join(full).replace("\\\n", "\n") + "\n")

print("built", len(pages), "pages;", "guide words:", {g["slug"][:24]: g["words"] for g in GUIDES})
