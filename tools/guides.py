"""Guides: problem-solution articles for building and estate managers.

Imported by build_site.py. Rules for every guide:
- plain British English, factual, no competitor names;
- no regulatory or certification claims, no invented statistics;
- general phrasing for dated facts ("the UK's analogue phone network is being retired");
- a direct answer at the top, key points, an FAQ, links to the pillar pages, a soft CTA.

Each guide: slug, title (<title>), h1, description (meta), summary (direct
answer), points (key points), sections [(h2, html)], faq [(q, a)], related
[(href, label)], published, modified.
"""

PUBLISHED = "2026-11-29"

GUIDES = [
# ─────────────────────────────────────────────────────────────────────────
{
"slug": "lift-emergency-phone-line-analogue-switch-off",
"title": "Lift emergency phone line and the analogue switch-off: what to do",
"h1": "What to do about your lift emergency phone line when the analogue line is switched off",
"description": "The UK's analogue phone network is being retired. What that means for the emergency phone in your lift, the options for keeping it working, and how to choose between them.",
"summary": "If your lift's emergency phone or autodialler runs over a traditional copper phone line, it needs a new way to connect before that line is withdrawn. The three usual routes are: move the existing equipment onto a digital line with a suitable adaptor, fit a mobile-network (GSM or 4G) autodialler, or use an intercom that runs over the building's internet connection. Whichever you choose, test it from inside the lift car and make sure someone is told when it stops working.",
"points": [
    "The UK's analogue (copper) telephone network is being retired, and lift lines that depend on it are affected.",
    "Find out exactly how each lift's emergency phone connects today before choosing a replacement.",
    "Options: a digital line with an adaptor, a mobile autodialler, or an internet-based intercom.",
    "Mobile signal inside lift cars and shafts is often weak; test it before relying on it.",
    "Whatever you fit, make sure faults are monitored and reported, not found during an emergency.",
],
"sections": [
("What is changing", """
<p>For decades, most lift emergency phones and autodiallers have used an ordinary analogue telephone line: a copper pair running from the exchange to the building, usually terminating in the lift motor room or a riser cupboard. The UK's analogue phone network is being retired and replaced with digital services that carry calls over broadband. Your communications provider will normally write to you before a line is migrated, but lift lines are easy to overlook because nobody uses them day to day.</p>
<p>When an analogue line is moved to a digital service, equipment that expects a traditional line can behave differently or stop working altogether. Some autodiallers rely on line voltage or on signalling that a digital adaptor does not reproduce faithfully, and a digital line generally needs local power, which raises the question of what happens during a power cut.</p>
"""),
("Step 1: find out what you actually have", """
<p>Before you choose anything, build a simple list for every lift in every building you manage:</p>
<ul>
<li>What is the emergency device in the lift car, and who maintains it?</li>
<li>How does it connect: an analogue line, a mobile SIM, or something else? Who pays for that line or SIM?</li>
<li>What number does it call, and who answers at that number, at every hour of the day?</li>
<li>When was it last tested with a real call from inside the car, and what happened?</li>
<li>Does it have battery backup, and when were the batteries last checked?</li>
</ul>
<p>This is often the most revealing part of the exercise. It is common to find lines billed to former managing agents, numbers that ring an office nobody staffs at night, or devices that have not been tested since they were installed.</p>
"""),
("Step 2: understand the three main options", """
<h3>Keep the existing equipment on a digital line</h3>
<p>Your provider or lift contractor may be able to move the line to a digital service with an adaptor, so the existing autodialler keeps working. This can be the least disruptive change, but check with your lift contractor that the specific equipment is known to work with the adaptor, and plan for power: a digital line and its router need electricity, so ask what backup is in place.</p>
<h3>Fit a mobile-network autodialler</h3>
<p>A GSM or 4G autodialler uses a SIM card instead of a fixed line. It removes the dependency on the phone line, and many buildings have chosen this route. The weak point is signal: a lift car is a metal box inside a concrete shaft, and mobile signal there is often poor or absent, particularly in taller buildings and basements. Our separate guide on <a href="/guides/lift-gsm-autodialler-signal-problems">why lift GSM autodiallers lose signal</a> covers what to check.</p>
<h3>Use an intercom over the building's internet connection</h3>
<p>An internet-based intercom carries the call over the building's broadband or Wi-Fi, so it does not depend on a phone line or on mobile signal inside the car. <a href="/lift-emergency-intercom">LiftLine's emergency intercom</a> works this way: the screen in the lift becomes a two-way intercom that calls a number you choose, with a backup number if there is no answer, and sends an urgent email with photos to your team. Because it relies on the building's connection and power, it is worth checking how resilient both are in each building.</p>
"""),
("Step 3: decide who answers, and test it", """
<p>Changing the technology is a good moment to revisit who actually receives the call. Options include a concierge desk, a managing agent's out-of-hours line, your lift maintenance company, or a 24-hour monitoring centre. Make sure the number is answered at all hours, that the person answering knows the building and lift from the call itself, and that there is a second number if the first is not answered.</p>
<p>Then test from inside the lift car, on more than one floor, at different times of day. A test from the motor room or the lobby tells you very little about what a trapped passenger will experience.</p>
"""),
("Step 4: make sure failures are noticed", """
<p>The most important question is not which technology you choose, but how you will find out when it stops working. A dialler that has quietly failed is only discovered when someone presses the button and nothing happens. Ask any supplier what is monitored, how often, and who is told when a fault is detected. Our guide on <a href="/guides/how-to-test-lift-emergency-phone">how to tell if your lift's emergency phone actually works</a> covers testing and monitoring in more detail.</p>
"""),
("Planning across a portfolio", """
<p>If you manage many buildings, treat the switch-off as a project rather than a series of letters. Keep one register of every lift line, its provider, migration date if known, chosen solution and last successful test. Prioritise buildings where lines are already showing faults, where mobile signal is known to be poor, or where residents are more vulnerable. Agree with each building's lift contractor who does what, so that nothing falls between the contractor, the communications provider and the managing agent.</p>
"""),
],
"faq": [
("Will my lift emergency phone stop working when the analogue line is switched off?",
 "It may. Equipment designed for a traditional analogue line can behave differently or stop working when the line is moved to a digital service. Check with your lift contractor and communications provider how each lift's emergency phone connects, and test it from inside the lift car after any change."),
("What are the options for a lift emergency phone after the analogue switch-off?",
 "The usual options are to keep the existing equipment on a digital line with a suitable adaptor, to fit a mobile-network (GSM or 4G) autodialler, or to use an intercom that runs over the building's internet connection, such as LiftLine."),
("Is a GSM autodialler the best replacement for a lift phone line?",
 "It removes the dependency on a fixed line, but mobile signal inside lift cars and shafts is often weak, especially in tall buildings. Test the signal from inside the car on several floors before relying on one."),
("How does LiftLine help with the phone line switch-off?",
 "LiftLine's emergency intercom runs over the building's internet connection from the screen in the lift, so it needs no phone line and no mobile signal in the car. Screens and alarm boxes are monitored around the clock, so faults are reported to the LiftLine team rather than discovered during an emergency."),
],
"related": [("/lift-emergency-intercom", "LiftLine emergency intercom"), ("/guides/lift-gsm-autodialler-signal-problems", "Why lift GSM autodiallers lose signal"), ("/guides/how-to-test-lift-emergency-phone", "How to tell if your lift's emergency phone works")],
},
# ─────────────────────────────────────────────────────────────────────────
{
"slug": "lift-gsm-autodialler-signal-problems",
"title": "Why lift GSM and 4G autodiallers lose signal (and what to check)",
"h1": "Why lift GSM and 4G autodiallers lose signal, and what to check",
"description": "Mobile-network lift autodiallers often struggle with signal inside lift cars and shafts. Why it happens, how to test it properly, and what to do if the signal is not good enough.",
"summary": "A GSM or 4G autodialler needs a usable mobile signal where its antenna is, and lift shafts are one of the hardest places in a building to get one: steel cars, concrete shafts, basements and tall buildings all weaken or block signal. Test a mobile autodialler with real calls from inside the car on several floors, check where its antenna is, keep an eye on its SIM and battery, and make sure someone is told when it cannot connect.",
"points": [
    "Lift cars are metal boxes in concrete shafts: mobile signal there is often weak or absent.",
    "Signal varies by floor, network and time; one good test call proves little.",
    "Antenna position matters more than the dialler itself.",
    "SIM contracts, credit and network changes can silently break a dialler.",
    "Without monitoring, a dialler that has lost signal is found only in an emergency.",
],
"sections": [
("Why lifts are hard places for mobile signal", """
<p>Mobile signal is radio, and radio is weakened by the materials a lift is made from. The lift car is usually steel, the shaft is concrete or masonry, and the machinery may sit in a basement or a roof-top motor room surrounded by more concrete. In a tall building the signal at the top of the shaft can be very different from the signal at the bottom, and the car itself moves through those differences all day.</p>
<p>Signal also depends on the network. A building can have good coverage on one network and poor coverage on another, and coverage can change when a nearby mast is altered, when new buildings go up around you, or when networks retire older services. Mobile networks are retiring older 2G and 3G services over time, so a dialler that only supports those may need replacing.</p>
<p>None of this means a mobile autodialler cannot work. It means you cannot assume it works because it was fine on the day it was installed.</p>
"""),
("Where the antenna is matters", """
<p>A mobile autodialler connects wherever its antenna is, not wherever the emergency button is. Ask your lift contractor where the antenna for each lift sits: on top of the car, in the shaft, in the motor room, or outside the building on a cable. An antenna mounted where signal is good can make an otherwise unreliable installation workable; one left inside a steel enclosure in a basement will struggle.</p>
"""),
("How to test it properly", """
<ul>
<li><strong>Test from inside the car.</strong> Press the emergency button as a passenger would, not from a test switch in the motor room.</li>
<li><strong>Test on several floors.</strong> Include the lowest and highest floors and any floor where the car tends to park.</li>
<li><strong>Test at different times.</strong> Mobile networks are busier at some times of day than others.</li>
<li><strong>Listen to the call quality.</strong> A call that connects but is too broken to understand is not a working call.</li>
<li><strong>Check who answered.</strong> Confirm the call reached the right person, and that they could tell which building and which lift it came from.</li>
<li><strong>Write it down.</strong> Keep a dated record of every test and its result for each lift.</li>
</ul>
<p>Your lift maintenance contractor and insurer can advise how often your lifts' emergency communication should be tested.</p>
"""),
("The quieter ways a mobile dialler stops working", """
<p>Signal is not the only risk. A mobile autodialler can stop working because its SIM contract has ended, a pay-as-you-go SIM has run out of credit or been deactivated for lack of use, the number it calls has changed, its backup battery has failed, or the network it uses has switched off an older service. Many of these happen without any visible sign in the lift.</p>
<p>Keep a register of every SIM: the network, who pays for it, the contract end date, and the number it calls. Put the renewal dates in someone's diary, not just the contractor's.</p>
"""),
("What to do if the signal is not good enough", """
<p>If testing shows weak or unreliable signal, the options include moving the antenna, trying a different network, fitting an external antenna, or using a connection that does not depend on mobile signal in the shaft at all. An intercom that runs over the building's internet connection, such as <a href="/lift-emergency-intercom">LiftLine's emergency intercom</a>, avoids the mobile-signal question entirely by using the building's broadband or Wi-Fi to the lift instead, so the practical check becomes whether the lift car has a reliable network connection.</p>
"""),
("Monitoring, not just installing", """
<p>Whatever technology you use, ask what happens when it stops working. Does anyone get told, and how quickly? A system that reports its own faults turns a hidden risk into a maintenance task. LiftLine screens report in regularly and the LiftLine team is alerted automatically when one stops reporting; alarm boxes send a heartbeat every few seconds and are reported if lost. See <a href="/guides/how-to-test-lift-emergency-phone">how to tell if your lift's emergency phone actually works</a> for a fuller checklist.</p>
"""),
],
"faq": [
("Why does my lift GSM autodialler have poor signal?",
 "Lift cars are usually steel and shafts are concrete or masonry, both of which weaken mobile signal. Signal also varies by floor, by network and over time, and depends heavily on where the dialler's antenna is mounted."),
("How do I test a lift GSM autodialler?",
 "Press the emergency button from inside the lift car on several floors, including the top and bottom, at different times of day. Check the call connects, is clear enough to understand, reaches the right person, and that they can tell which building and lift it came from. Record every test."),
("Can a GSM lift dialler stop working without anyone noticing?",
 "Yes. Expired SIM contracts, deactivated pay-as-you-go SIMs, failed batteries, changed numbers and retired network services can all stop a dialler working with no visible sign in the lift, unless the system is monitored."),
("Is there an alternative to a GSM autodialler in a lift?",
 "Yes. An intercom that runs over the building's internet connection, such as LiftLine, does not depend on mobile signal in the shaft. LiftLine's screens and alarm boxes are also monitored around the clock."),
],
"related": [("/lift-emergency-intercom", "LiftLine emergency intercom"), ("/guides/lift-emergency-phone-line-analogue-switch-off", "The analogue switch-off and your lift phone line"), ("/guides/how-to-test-lift-emergency-phone", "How to test your lift's emergency phone")],
},
# ─────────────────────────────────────────────────────────────────────────
{
"slug": "how-to-test-lift-emergency-phone",
"title": "How to tell if your lift's emergency phone actually works",
"h1": "How to tell if your lift's emergency phone actually works: testing and monitoring",
"description": "A practical checklist for testing a lift emergency phone or intercom from inside the car, keeping numbers and records up to date, and making sure failures are reported automatically.",
"summary": "The only reliable way to know a lift's emergency phone works is to test it as a passenger would: press the button inside the car, check the call connects clearly to someone who answers and knows where it came from, and record the result. Between tests, a system that monitors itself and reports faults automatically is far better than one that is only checked occasionally.",
"points": [
    "Test from inside the car, using the button a passenger would use.",
    "Check the whole chain: connection, call quality, who answers, and what they know.",
    "Keep contact numbers, SIMs and contracts on a register with renewal dates.",
    "Record every test with the date, lift, result and who carried it out.",
    "Prefer systems that report their own faults between tests.",
],
"sections": [
("Why emergency phones fail quietly", """
<p>A lift emergency phone is used rarely, often never. That makes it unusual among building systems: if it breaks, nobody notices until the day it matters. Lines are migrated, SIM contracts end, batteries age, numbers change when a managing agent or concierge contract changes, and equipment is disconnected during unrelated work. Any one of these can leave a lift with a button that does nothing.</p>
"""),
("A practical test, step by step", """
<ol>
<li><strong>Tell the people who answer.</strong> Let the receiving desk or monitoring centre know a test is coming, so it is not treated as a real emergency.</li>
<li><strong>Use the passenger's button.</strong> Stand in the lift car and press the emergency button the way a passenger would.</li>
<li><strong>Time the connection.</strong> Note how long it takes for someone to answer.</li>
<li><strong>Check two-way speech.</strong> Can you hear them clearly, and can they hear you from a normal standing position?</li>
<li><strong>Check identification.</strong> Could they tell which building and which lift the call came from without asking?</li>
<li><strong>Check the backup.</strong> If there is a second number for when the first does not answer, test that path too.</li>
<li><strong>Record the result.</strong> Date, building, lift, who tested, who answered, and any problems found.</li>
</ol>
<p>Your lift maintenance contractor and insurer can advise how often testing should take place for your lifts.</p>
"""),
("Keep the paperwork current", """
<p>Many failures are administrative rather than technical. Keep a register for every lift with the emergency number it calls, who answers that number and when, the line or SIM it uses, who pays for it, contract end dates and the date of the last successful test. Review it whenever a concierge, managing agent or monitoring contract changes.</p>
"""),
("Monitoring between tests", """
<p>Periodic testing tells you the phone worked on the day of the test. Monitoring tells you when it stops working on any other day. Ask every supplier the same questions: what exactly is checked, how often, and who is told when something fails?</p>
<p>LiftLine's <a href="/lift-emergency-intercom">emergency intercom</a> is monitored around the clock. Every screen reports in regularly; if one stops reporting for 20 minutes (screen off, app closed or no internet connection) the LiftLine team is alerted automatically, and again when it comes back. A LiftLine alarm box sends a heartbeat every five seconds; if it is lost for a minute it is reported and the team is emailed. The <a href="/features/console">console</a> also warns when a screen's volume is low or its microphone or camera is blocked, any of which would stop a call working properly.</p>
"""),
("Testing without alarming anyone", """
<p>Tests should be realistic without causing a real call-out. LiftLine estates can be put into test mode: calls and alert emails are clearly marked as a test, and the person who answers hears &ldquo;TEST CALL&rdquo; before being connected. Every press, confirmation and call outcome is kept in the console's audit log, which gives you a record of tests alongside any real presses.</p>
"""),
("What good looks like", """
<ul class="checks">
<li>Every lift has a known, tested way to call for help.</li>
<li>The receiving number is answered at all hours by someone who knows the building.</li>
<li>Calls identify the building and lift automatically.</li>
<li>There is a backup number if the first is not answered.</li>
<li>Faults are reported automatically, not discovered in an emergency.</li>
<li>There is a dated record of tests for each lift.</li>
</ul>
"""),
],
"faq": [
("How do I test a lift emergency phone?",
 "Warn whoever answers, then press the emergency button from inside the lift car as a passenger would. Check the call connects, two-way speech is clear, the person answering can tell which building and lift it is, any backup number works, and record the result."),
("How often should a lift emergency phone be tested?",
 "Your lift maintenance contractor and insurer can advise on the right frequency for your lifts. Between tests, a system that monitors itself and reports faults automatically gives much better assurance."),
("How is the LiftLine emergency intercom monitored?",
 "LiftLine screens report in regularly and the LiftLine team is alerted automatically if one stops reporting for 20 minutes, and again when it recovers. Alarm boxes send a heartbeat every five seconds and are reported if lost for a minute. The console also warns about low volume or a blocked microphone or camera."),
("Can I test LiftLine without triggering a real alert?",
 "Yes. An estate can be put into test mode, so calls and emails are marked as a test and the person who answers hears TEST CALL before being connected."),
],
"related": [("/lift-emergency-intercom", "LiftLine emergency intercom"), ("/features/alarm-button", "Lift alarm button link"), ("/features/console", "The LiftLine console")],
},
# ─────────────────────────────────────────────────────────────────────────
{
"slug": "communicating-building-notices-to-residents",
"title": "How to communicate building notices to residents effectively",
"h1": "How to communicate building notices to residents: lifts, noticeboards or email?",
"description": "Comparing paper noticeboards, email, apps and lift screens for building notices, and how to make sure residents actually see maintenance, safety and community messages.",
"summary": "Use more than one channel, and put the most time-sensitive messages where residents already look. Email reaches people who are signed up, paper noticeboards reach whoever stops to read them, and a screen in the lift reaches almost everyone who uses the building, every day. Keep notices short, put the date and the action in the title, schedule them to appear and disappear on time, and remove them when they are out of date.",
"points": [
    "Residents miss notices because they are in the wrong place, out of date or too long.",
    "The lift is one of the few places almost every resident passes daily.",
    "Lead with the action and the date: what, when, and what to do.",
    "Schedule notices to start and stop automatically so stale ones never linger.",
    "Mark genuinely important notices differently so they stand out.",
],
"sections": [
("Why notices get missed", """
<p>Most building managers have had the experience: a water shut-off was announced by email and on the noticeboard, and residents still say they were never told. Notices are missed for predictable reasons. Email lists are incomplete, especially with tenants who change often. Paper noticeboards fill up with old notices until nobody reads them. Long notices bury the one line that matters. And a notice put up a week early is forgotten by the day it applies.</p>
"""),
("Comparing the channels", """
<table class="facts">
<tr><th scope="row">Email</th><td>Good for detail and a record of what was sent. Only reaches residents on the list, and is easily lost among other mail.</td></tr>
<tr><th scope="row">Paper noticeboard</th><td>Cheap and visible in the lobby. Quickly cluttered, rarely updated, and easy to walk past.</td></tr>
<tr><th scope="row">Resident app or portal</th><td>Useful for those who install it; many residents never do.</td></tr>
<tr><th scope="row">Lift screen</th><td>Seen by nearly everyone who uses the lift, several times a day, with nothing else to look at. Best for short, timely messages.</td></tr>
</table>
<p>These are not either-or choices. The most reliable approach uses email for detail and records, and a screen in the lift for the short version that everyone will see.</p>
"""),
("Writing notices people read", """
<ul>
<li><strong>Put the action and date in the title.</strong> &ldquo;Hot water off · Tuesday 9:00&ndash;16:00&rdquo; is better than &ldquo;Boiler maintenance notice&rdquo;.</li>
<li><strong>Keep it short.</strong> Two or three sentences on a screen; link to the detail elsewhere if needed.</li>
<li><strong>Say what residents should do.</strong> Store water, move cars, keep windows closed, contact the concierge.</li>
<li><strong>Use a picture when it helps.</strong> A map of the closed entrance or a QR code for a form saves words.</li>
<li><strong>Mark urgency honestly.</strong> If everything is urgent, nothing is.</li>
</ul>
"""),
("Timing: start and stop on schedule", """
<p>Stale notices are worse than none, because they teach residents to ignore the board. Schedule each notice with a start date and an end date so it appears when it becomes relevant and disappears when it is over. For planned works, run a notice a few days ahead and again on the day.</p>
"""),
("How LiftLine handles notices", """
<p><a href="/features/notices">LiftLine building notices</a> are written in a web console and appear on the lift screens within a few minutes. Each notice has a category shown above the title (Important, Estate Manager, Building Works, Safety, Community or Other), and Important notices have a red heading so they stand out. Notices can include pictures, from a small inline image to a full-screen poster or QR code. Each one has a start and end date and can be shown in every lift or only the lifts it concerns, such as the lift being serviced.</p>
<p>On the screen, one notice plays between each of the <a href="/digital-information-screen">information screens</a> (news, weather, transport), and notices take turns, so residents see them regularly without the screen becoming a wall of text.</p>
"""),
("Making notices accessible to everyone", """
<p>Not every resident reads English fluently, and not every resident reads long text easily. Use plain words and short sentences, put numbers and times in figures, and use a simple picture or symbol where it helps, such as a tap with a cross for a water shut-off. For notices that matter to safety, consider a short version in the main languages spoken in the building, and make sure the concierge or estate office can explain it in person. Large, high-contrast text on a screen is easier to read than small print on a crowded board.</p>
"""),
("A simple routine", """
<ol>
<li>Email the full notice to residents and keep a copy.</li>
<li>Post the short version to the lift screens with start and end dates.</li>
<li>For works, schedule a reminder for the day itself.</li>
<li>Remove or let expire anything out of date, on paper and on screen.</li>
</ol>
"""),
],
"faq": [
("What is the best way to communicate notices to residents?",
 "Use more than one channel: email for detail and a record, and a screen in the lift for the short version almost everyone will see. Keep notices short, put the action and date in the title, and schedule them to appear and disappear on time."),
("Why do residents miss building notices?",
 "Common reasons are incomplete email lists, cluttered paper noticeboards, notices that are too long, and notices posted too early or left up after they are out of date."),
("Can I show a notice in only one lift?",
 "With LiftLine, yes. Each notice can be shown in every lift on the estate or only in chosen lifts, with its own start and end dates."),
("How quickly do LiftLine notices appear on the screens?",
 "Within a few minutes. Screens check for new notices every two minutes."),
],
"related": [("/features/notices", "LiftLine building notices"), ("/digital-information-screen", "Digital information screen"), ("/features/console", "The LiftLine console")],
},
# ─────────────────────────────────────────────────────────────────────────
{
"slug": "residential-lift-advertising-income",
"title": "How residential buildings can earn income from lift advertising",
"h1": "How residential buildings can earn income from lift advertising",
"description": "How lift advertising works in residential buildings, the two common ways to sell it, what makes it worth paying for, and how to keep it respectful to residents.",
"summary": "A screen in the lift can carry full-screen adverts between useful information, turning a captive, repeat audience of residents into advertising space. Buildings usually earn from it in one of two ways: a revenue share, where a provider such as LiftLine sells the slots and shares the income, or by selling the space themselves to local businesses and keeping all of it. The screen must stay useful first, or residents stop looking.",
"points": [
    "Residents use the lift several times a day: a local, repeat audience.",
    "Two models: revenue share with a provider, or sell it yourself and keep it all.",
    "Local businesses such as cafés, gyms, dry cleaners and estate agents are natural advertisers.",
    "Keep adverts to a sensible share of screen time so the screen stays useful.",
    "No tracking of residents is needed to make lift advertising work.",
],
"sections": [
("Why the lift works as advertising space", """
<p>A lift journey is short, but it happens to the same people several times a day, and there is little else to look at. For a business within walking distance, such as a café, gym, dry cleaner, takeaway, nursery or estate agent, residents of a nearby building are exactly the customers they want. A screen in the lift reaches them in a way a leaflet through the door rarely does.</p>
"""),
("The two common income models", """
<h3>Revenue share</h3>
<p>A provider sells the advertising slots on the building's screens and shares the revenue with the building. The building does not need to find advertisers or handle sales. With <a href="/lift-advertising-screens">LiftLine</a>, this is one of the two options available.</p>
<h3>Sell it yourself</h3>
<p>The building sells the advertising space directly, often to local businesses it already has relationships with, and keeps all of the revenue. This suits buildings with an active estate team or commercial units on the ground floor. With LiftLine, the building uploads and schedules the adverts itself in the console.</p>
<p>Which suits you depends on how much time the estate team has for sales, and whether there are obvious local advertisers already.</p>
"""),
("What makes the space worth paying for", """
<ul>
<li><strong>A screen people actually look at.</strong> If the screen shows useful information, such as departures, weather and building notices, residents glance at it every journey. That attention is what advertisers are paying for.</li>
<li><strong>Full-screen adverts.</strong> An advert that fills the screen for its turn, with nothing competing, is far more noticeable than a small banner.</li>
<li><strong>A clear call to action.</strong> A QR code in the artwork lets a resident act on an offer straight away.</li>
<li><strong>Flexible campaigns.</strong> Start and end dates, and the choice of which lifts show an advert, make it easy to sell short local campaigns.</li>
</ul>
"""),
("Keeping it respectful to residents", """
<p>Residents live in the building; it is their home, not a shopping centre. Keep adverts to a sensible share of screen time, keep them appropriate for a residential setting, and make sure building notices always take priority. LiftLine plays one advert per rotation, after the information screens and a notice, and adverts take turns. LiftLine screens have no advertising trackers and collect no data about the people who travel in the lift; adverts are simply images scheduled in the console.</p>
"""),
("Questions to agree before you start", """
<ul>
<li><strong>Which model?</strong> A revenue share with the provider, or selling the space yourself and keeping the revenue.</li>
<li><strong>What is acceptable?</strong> Agree categories you will not carry, for example gambling, alcohol or anything unsuitable for children who use the lift.</li>
<li><strong>Who decides?</strong> Name the person who approves each advert, and how residents can raise a concern about one.</li>
<li><strong>How much screen time?</strong> Decide how often adverts appear relative to information and notices, and keep to it.</li>
<li><strong>Where does the money go?</strong> Agree with the freeholder and residents how income is used, for example to offset the service charge or fund improvements.</li>
</ul>
<p>Settling these at the start avoids awkward conversations later, and makes it easier to explain the screens to residents.</p>
"""),
("Practicalities", """
<ul>
<li><strong>Artwork:</strong> portrait, full-screen images. Ask your provider for exact sizes.</li>
<li><strong>Approval:</strong> decide who approves adverts before they go live.</li>
<li><strong>Scheduling:</strong> set start and end dates so campaigns end on time.</li>
<li><strong>Lobby screens:</strong> a large portrait screen in reception can carry the same adverts.</li>
<li><strong>Accounting:</strong> agree how income is recorded and whether it offsets the service charge.</li>
</ul>
"""),
],
"faq": [
("How can a residential building earn money from lift advertising?",
 "By showing full-screen adverts on screens in the lift. Buildings usually either take a revenue share, where a provider such as LiftLine sells the slots and shares the revenue, or sell the space themselves to local businesses and keep all of the revenue."),
("Who advertises in residential lifts?",
 "Typically local businesses within walking distance, such as cafés, gyms, dry cleaners, takeaways, nurseries and estate agents, which want to reach the residents of nearby buildings."),
("Do lift adverts track residents?",
 "They do not need to. LiftLine screens have no advertising trackers and collect no data about people in the lift; adverts are images scheduled in the console."),
("How often are adverts shown on LiftLine screens?",
 "One advert plays per rotation, after the information screens and a building notice, and adverts take turns so no single advertiser takes over."),
],
"related": [("/lift-advertising-screens", "LiftLine lift advertising"), ("/digital-information-screen", "Digital information screen"), ("/features/console", "The LiftLine console")],
},
# ─────────────────────────────────────────────────────────────────────────
{
"slug": "digital-screens-in-residential-lifts",
"title": "Digital screens in residential lifts: what to consider",
"h1": "Digital screens in residential lifts: power, connectivity, mounting and management",
"description": "What to think about before fitting digital screens in residential lifts: power, network connection, mounting, content, remote management, resilience and who looks after them.",
"summary": "Before fitting screens in residential lifts, plan five things: power to the car, a reliable network connection, secure mounting that suits the car, content that stays useful without daily effort, and remote management so nobody has to visit the lift to fix or update a screen. Ask how the screen behaves when the connection drops, and who is told when it goes offline.",
"points": [
    "Power and network to a moving lift car need planning with your lift contractor.",
    "A screen without a reliable connection quickly becomes a blank screen.",
    "Lock the device to its app so passengers cannot change it.",
    "Content should update itself: transport, weather, news, scheduled notices.",
    "Remote pairing, monitoring and offline handling save site visits.",
],
"sections": [
("Power", """
<p>A screen in the car needs power, which in a lift usually means bringing a supply through the travelling cable or using a supply already available in the car. This is work for your lift contractor, who will know what the car can support. Agree it early, because it often decides where the screen can go.</p>
"""),
("Connectivity", """
<p>Almost every useful feature of a lift screen depends on a network connection: live transport, weather, news, notices and adverts, and any emergency intercom. The usual options are the building's Wi-Fi reaching the car, a dedicated access point serving the lift, or a wired connection via the travelling cable. Test the connection with the car at the top, the bottom and in between, since signal in a shaft can vary along its length. Some providers can extend Wi-Fi into the lift car as part of the installation; LiftLine offers lift Wi-Fi as an optional extra.</p>
"""),
("Mounting and the device", """
<ul>
<li><strong>Orientation:</strong> portrait suits most car walls and reads well at close range.</li>
<li><strong>Position:</strong> at a height people can read standing, clear of the car's controls and safety signage.</li>
<li><strong>Security:</strong> a lockable mount so the device cannot be removed.</li>
<li><strong>Locked to one app:</strong> LiftLine iPads are supervised and locked to the LiftLine app through Apple device management, so passengers cannot leave the app or change settings.</li>
</ul>
"""),
("Content that looks after itself", """
<p>A screen that needs someone to update it every day will soon show last month's content. The most sustainable screens mix information that updates itself, such as live departures, line status, weather and headlines, with building notices that are scheduled in advance. On LiftLine's <a href="/digital-information-screen">digital information screen</a>, the order of screens and how long each stays up are set centrally, screens with nothing to show are skipped, and notices appear and disappear on their own dates.</p>
"""),
("Remote management", """
<p>Every visit to a lift costs time and often needs the lift taking out of service. Look for:</p>
<ul>
<li><strong>Remote pairing:</strong> a LiftLine screen shows a short code, and a manager pairs it to the building and lift from a web console. Nothing is typed in the lift.</li>
<li><strong>Central settings:</strong> notices, adverts, transport stops, weather location, emergency and music settings all managed from one <a href="/features/console">console</a>.</li>
<li><strong>Device health:</strong> which screens are online, when each last reported in, and warnings such as low volume.</li>
</ul>
"""),
("When the connection drops", """
<p>Connections fail occasionally. A well-designed screen keeps showing the last good content, then shows a clear message rather than an error page, and recovers by itself when the connection returns. LiftLine screens show a clean &ldquo;We will be back soon&rdquo; card after three failed attempts and recover automatically, and the LiftLine team is alerted when a screen stops reporting in.</p>
"""),
("Who looks after it", """
<p>Decide at the outset who is responsible for each part: the lift contractor for power and anything inside the car's structure, the provider for the screen, software and monitoring, and the estate team for content such as notices. Write down who to call when a screen is blank, damaged or showing something it should not, and make sure the concierge knows. Agree how quickly faults will be looked at, and check that the screen's cleaning and any damage are covered. A screen that everyone assumes someone else is looking after is the one that stays blank for weeks.</p>
"""),
("Lobbies too", """
<p>A large portrait screen in reception can show the same building content as the lift screens. LiftLine has a native app for portrait digital totems, managed from the same console. See <a href="/features/hardware">LiftLine screens and hardware</a>.</p>
"""),
],
"faq": [
("What do I need to install a screen in a residential lift?",
 "Power to the lift car, a reliable network connection in the car, a secure mount, content that updates itself, and a way to manage the screen remotely. Your lift contractor should be involved in power and cabling."),
("How do lift screens connect to the internet?",
 "Usually through the building's Wi-Fi reaching the lift car, a dedicated access point for the lift, or a wired connection. Test the connection at the top and bottom of the shaft."),
("What happens if a LiftLine screen loses its connection?",
 "It keeps the last good content, shows a clean We will be back soon card after three failed attempts, and recovers by itself when the connection returns. The LiftLine team is alerted when a screen stops reporting in."),
("Can passengers tamper with a LiftLine screen?",
 "LiftLine iPads are locked to the LiftLine app through Apple device management, so passengers cannot leave the app or change its settings."),
],
"related": [("/features/hardware", "LiftLine screens and hardware"), ("/digital-information-screen", "Digital information screen"), ("/features/console", "The LiftLine console")],
},
# ─────────────────────────────────────────────────────────────────────────
{
"slug": "reducing-false-alarms-lift-emergency-buttons",
"title": "Reducing false alarms from lift emergency buttons",
"h1": "Reducing false alarms from lift emergency buttons",
"description": "Why lift emergency buttons are pressed by mistake, what false alarms cost, and practical ways to reduce them: spoken guidance, confirm or hold to call, automatic cancel, photos and signage.",
"summary": "Most false alarms come from curious, accidental or impatient presses, often by children or by people who walk away. Reduce them by asking the passenger to confirm before a call is placed (tap Confirm or hold the button for a few seconds), giving clear spoken guidance, cancelling unconfirmed presses automatically, recording what happened so repeat misuse can be traced, and using clear signage, while keeping it quick and simple for someone who is genuinely trapped.",
"points": [
    "False alarms waste call-outs and make real alarms easier to dismiss.",
    "Ask for a deliberate confirmation before calling, but keep it easy.",
    "Spoken guidance tells the passenger exactly what to do.",
    "Unconfirmed presses can cancel themselves automatically.",
    "A record of each press, with photos, helps trace repeat misuse.",
],
"sections": [
("Why false alarms happen", """
<p>Emergency buttons are pressed for many reasons other than emergencies: children curious about a red button, a bag or shoulder pressing it by accident, someone impatient with a slow lift, or a passenger who presses it, hears nothing obvious and walks away. Each one can lead to a call to a concierge, a monitoring centre or a lift engineer, sometimes an engineer's visit, and the cost and disruption that come with it.</p>
<p>The less obvious cost is trust. If the people who answer hear mostly false alarms, there is a risk that real ones are treated with less urgency.</p>
"""),
("The balance to strike", """
<p>Any measure to reduce false alarms must not make it harder for a genuinely trapped person to get help. That means confirmation should be simple, the instructions clear, and there should be more than one way to confirm, for example tapping a large button on screen or holding the physical button down.</p>
"""),
("Practical measures", """
<h3>Ask for confirmation</h3>
<p>Instead of calling immediately on the first press, ask &ldquo;Are you trapped in the lift?&rdquo; and wait for a deliberate confirmation. With LiftLine the passenger can tap Confirm on the screen or press and hold the emergency button for at least five seconds. If a LiftLine alarm box links the lift's own alarm button, holding that button for five seconds also confirms.</p>
<h3>Give spoken guidance</h3>
<p>A short spoken instruction removes doubt about what to do next. LiftLine plays a spoken instruction when the button is pressed, telling the passenger to hold the button or press Confirm, and a second message once the call is being made. Any background music stops the moment the button is pressed.</p>
<h3>Cancel unconfirmed presses automatically</h3>
<p>If nobody confirms within a set time, the alert can stand down by itself. On LiftLine, unconfirmed presses cancel automatically after 20 seconds and no call is made; a Cancel button is also on screen.</p>
<h3>Record what happened</h3>
<p>Knowing when presses happen, and seeing who is in the lift, helps trace repeated misuse. LiftLine's front camera takes three still photos when the button is pressed (not video), attached to the alert email and deleted after 90 days, and every press, confirmation and cancellation is kept in the console's audit log.</p>
<h3>Use clear signage</h3>
<p>A clear notice explaining how the emergency button works, and that the camera takes photos when it is pressed, discourages casual presses and reassures genuine users. LiftLine can provide customised lift signage on request.</p>
"""),
("Talking to residents", """
<p>Residents are more likely to respect the emergency button if they understand why it matters. When a new system is fitted, explain it in a short notice and on the lift screen: how it works, what happens when it is pressed, who answers, and that misuse causes call-outs that the building pays for. If a pattern of false presses points to particular households, a polite word is often more effective than a general warning. Keep the message positive: the button is there for anyone who needs it, and nobody should hesitate to use it in a real emergency.</p>
"""),
("Reviewing your false alarms", """
<ol>
<li>Look at when false presses happen: school holidays and weekends often stand out.</li>
<li>Check whether particular lifts account for most of them.</li>
<li>Review photos and logs where available to understand the cause.</li>
<li>Adjust signage, and talk to residents where a pattern points to a household.</li>
</ol>
<p>See <a href="/lift-emergency-intercom">LiftLine's emergency intercom</a> for how the full flow works, from press to call.</p>
"""),
],
"faq": [
("How can I reduce false alarms from a lift emergency button?",
 "Ask the passenger to confirm before a call is placed, give clear spoken guidance, cancel unconfirmed presses automatically, keep a record of presses so misuse can be traced, and use clear signage, while keeping confirmation easy for someone who is genuinely trapped."),
("How does LiftLine prevent false alarms?",
 "One press does not call anyone. A spoken instruction plays and the passenger confirms by tapping Confirm or holding the button for at least five seconds. Unconfirmed presses cancel automatically after 20 seconds. Each press is logged with three still photos."),
("Does asking for confirmation delay help for a trapped passenger?",
 "Only by a few seconds, and it should always be simple. With LiftLine the passenger can confirm by tapping a large Confirm button or by holding the emergency button for five seconds."),
("Do you provide signage for the emergency button?",
 "Yes. LiftLine can provide customised lift signage on request, such as notices explaining the emergency button and that the camera takes photos when it is pressed."),
],
"related": [("/lift-emergency-intercom", "LiftLine emergency intercom"), ("/features/alarm-button", "Lift alarm button link"), ("/guides/how-to-test-lift-emergency-phone", "How to test your lift's emergency phone")],
},
# ─────────────────────────────────────────────────────────────────────────
{
"slug": "background-music-communal-areas-lifts",
"title": "Background music in lifts and communal areas: licensing and practicalities",
"h1": "Background music in communal areas and lifts: licensing and practicalities",
"description": "Playing radio or music in lifts, lobbies and communal areas of residential buildings: music licences, choosing stations, volume and hours, and making sure music never gets in the way of an emergency.",
"summary": "Background music can make lifts and lobbies feel calmer and more welcoming, but plan it properly. Buildings normally need a music licence, such as TheMusicLicence from PPL PRS, to play radio or music in communal areas. Choose an inoffensive station, keep the volume modest, set the hours so it is quiet at night, give residents a way to raise concerns, and make sure the music stops instantly if anyone presses the emergency button.",
"points": [
    "Buildings normally need a music licence, such as TheMusicLicence, for communal areas.",
    "Choose stations that suit a shared, residential space.",
    "Keep volume modest and set sensible hours and days.",
    "Allow individual lifts or screens to be switched off.",
    "Music must stop instantly when an emergency button is pressed.",
],
"sections": [
("Why play music in a lift or lobby?", """
<p>A quiet lift can feel awkward, and a silent lobby can feel empty. Gentle background music softens both, masks mechanical noise and gives a building a more cared-for feel. Done badly, it irritates residents who hear it several times a day, so it is worth getting the details right.</p>
"""),
("Licensing", """
<p>Playing radio or recorded music in communal areas, such as lifts, lobbies and reception, is normally treated as playing music in public, and buildings normally need a music licence, such as TheMusicLicence from PPL PRS. Check the position for your building with the licensing body before switching music on, and keep the licence details with the building's records. LiftLine's music is off by default, and the console reminds you to check the licence before turning it on.</p>
"""),
("Choosing what to play", """
<ul>
<li><strong>Suit the space:</strong> classical, easy listening or chill-out stations tend to work better in shared spaces than talk or chart stations.</li>
<li><strong>Think about adverts and news:</strong> commercial stations carry adverts and news bulletins, which some buildings prefer to avoid.</li>
<li><strong>Be consistent:</strong> one well-chosen station per building usually works better than frequent changes.</li>
<li><strong>Think about the building:</strong> a busy city-centre block with a concierge may suit something livelier in the lobby than a quiet retirement development does in its lifts. If in doubt, choose the calmer option.</li>
</ul>
"""),
("Volume, hours and days", """
<p>Background music should sit in the background. Set the volume low enough that two people can talk comfortably, and set hours so it is quiet late at night and early in the morning. Some buildings prefer music only on weekdays or only in daytime hours. Give residents an easy way to raise concerns, and be willing to switch off music in a particular lift if it causes a problem.</p>
"""),
("Music and emergencies", """
<p>Music in a lift must never get in the way of an emergency. If a passenger presses the emergency button, they need to hear instructions and speak to whoever answers. With LiftLine, background music stops the instant the emergency button (or the lift's own alarm button, via the alarm box) is pressed, and resumes a few seconds after the emergency ends. The music plays at its own volume setting, separate from the emergency call.</p>
"""),
("A practical checklist", """
<ol>
<li>Check the building has, or obtains, the right music licence for communal areas.</li>
<li>Ask residents or the residents' association whether they would welcome music, and where.</li>
<li>Choose a station that suits a shared residential space.</li>
<li>Set a modest volume and test it in the lift with the doors closed.</li>
<li>Set hours and days, for example 07:00 to 22:00 every day.</li>
<li>Decide which lifts or areas should stay quiet, such as a lift beside bedrooms.</li>
<li>Test that the music stops when the emergency button is pressed.</li>
<li>Review after a month, and adjust if residents raise concerns.</li>
</ol>
<p>Writing the decisions down, with the licence details, makes it easy for a new estate manager to pick up later.</p>
"""),
("How LiftLine background music works", """
<p><a href="/features/music">LiftLine background music</a> is controlled per estate from the console: switch it on, choose a station from a list of UK radio stations managed centrally by LiftLine, and set the volume, hours and days. Individual screens can be switched on or off. If a stream drops, the screen reconnects by itself. Lobby totems can play the estate's music too.</p>
"""),
],
"faq": [
("Do I need a licence to play music in a lift or lobby?",
 "Usually, yes. Buildings normally need a music licence, such as TheMusicLicence from PPL PRS, to play radio or music in communal areas such as lifts and lobbies. Check with the licensing body for your building."),
("What kind of music suits a residential lift?",
 "Calm, inoffensive stations such as classical, easy listening or chill-out usually work best. Many buildings avoid talk stations and those with frequent adverts or news."),
("What happens to the music if someone presses the emergency button?",
 "With LiftLine, the music stops the instant the emergency button or the lift's alarm button is pressed, and resumes a few seconds after the emergency ends."),
("Can music be switched off in one lift only?",
 "Yes. LiftLine music is set per estate, and individual screens can be switched on or off."),
],
"related": [("/features/music", "LiftLine background music"), ("/lift-emergency-intercom", "LiftLine emergency intercom"), ("/features/console", "The LiftLine console")],
},
]
