"""Site facts for Kennedy Executive Travel, taken from the 2026 site. Change wording and prices here, then rebuild."""

SITE = 'https://kennedyexecutivetravel.co.uk'
PHONE = '07961 834 904'
PHONE_TEL = '+447961834904'
WA = 'https://wa.me/447961834904'
EMAIL = 'kennedyexecutivetravel@gmail.com'
SOCIAL = [('Facebook', 'https://www.facebook.com/kennedykabs'), ('Instagram', 'https://www.instagram.com/kennedy_executive_travel'),
          ('TikTok', 'https://www.tiktok.com/@kennedy.executive'), ('X', 'https://x.com/kennedy_travel')]
AREAS = ['Glasgow', 'Edinburgh', 'Central Scotland', 'Fife', 'The Lothians', 'Hamilton and East Kilbride', 'All UK airports', 'Long distance on request']

LOCAL_BUSINESS = {
    '@context': 'https://schema.org', '@type': 'LocalBusiness', '@id': SITE + '/#business', 'name': 'Kennedy Executive Travel',
    'description': 'Chauffeur travel across Glasgow, Edinburgh and Central Scotland: VIP, executive and group vehicles for airport transfers, weddings, events and tours.',
    'url': SITE + '/', 'telephone': '+44 7961 834904', 'email': EMAIL, 'image': SITE + '/assets/images/og-image.jpg', 'logo': SITE + '/assets/images/logo.png',
    'priceRange': '££', 'areaServed': ['Glasgow', 'Edinburgh', 'Central Scotland', 'Fife', 'The Lothians'],
    'address': {'@type': 'PostalAddress', 'addressRegion': 'Central Scotland', 'addressCountry': 'GB'},
    'aggregateRating': {'@type': 'AggregateRating', 'ratingValue': '5.0', 'reviewCount': '100', 'bestRating': '5'},
    'sameAs': [u for _, u in SOCIAL],
}

JOURNEY_TYPES = [(x, x) for x in ['Airport Transfer', 'Wedding', 'Prom', 'Birthday', 'Hen / Stag', 'Concert / Event', 'Corporate Travel', 'Golf Day', 'Private Tour']] + [('Santa Visit', 'Santa VIP Visit'), ('Other', 'Other')]
FORM_VEHICLES = [('Rolls-Royce Ghost', 'Rolls-Royce Ghost (VIP)'), ('Bentley Flying Spur', 'Bentley Flying Spur (VIP)'), ('Mercedes G-Wagon', 'Mercedes G-Wagon (VIP)'),
                 ('Mercedes Maybach', 'Mercedes Maybach (VIP)'), ('Audi SQ7', 'Audi SQ7 (VIP)'), ('Mercedes V-Class', 'Mercedes V-Class (Executive)'),
                 ('Mercedes C-Class', 'Mercedes C-Class (Executive)'), ('Porsche Cayenne S', 'Porsche Cayenne S (Executive)'), ('Standard Taxi', 'Standard taxi, 1 to 4 passengers'),
                 ('People Carrier 5-8', 'People carrier, 5 to 8 passengers'), ('People Carrier XXL', 'People carrier XXL, 5 to 8 with extra luggage'),
                 ('Mini Bus 9-11 Seater', 'Mini bus, 9 to 11 passengers'), ('Mini Bus 12-14 Seater', 'Mini bus, 12 to 14 passengers'), ('Mini Bus 15-16 Seater', 'Mini bus, 15 to 16 passengers'),
                 ('Wheelchair Accessible Minibus', 'Wheelchair accessible minibus, 8 passengers')]

seq = lambda pre, n, start=1, pad=0: ['%s%0*d' % (pre, pad, i) for i in range(start, n + 1)]

CARS = [
    dict(slug='rolls-royce', name='Rolls-Royce Ghost', make='Rolls-Royce', model='Ghost', range='VIP range · New', new=True, price='349', pax='Up to 4', engine='6.6L V12', engine_l='Petrol',
         line='Up to 4 passengers · 6.6L V12', form='Rolls-Royce Ghost', card='RR-hero', hero='RR-hero', cta='RR-01',
         headline='Our newest <em>arrival.</em>',
         p1="Some cars are driven; the Ghost is experienced. It's the newest addition to our fleet and the most prestigious vehicle we offer: a hand-finished cabin paired with a 6.6-litre V12 that delivers power with almost no sound at all.",
         p2='Rear passengers get individual climate control, the finest leather and a whisper-quiet cabin built for reflection as much as arrival. This is the car we keep for moments that call for something beyond VIP.',
         best=['Red-carpet and high-profile arrivals', 'Weddings that call for something extraordinary', 'Milestone celebrations and anniversaries', 'Executives and guests who expect the very best'],
         specs=[('Make and model', 'Rolls-Royce Ghost'), ('Passengers', 'Up to 4'), ('Engine', '6.6L V12 petrol'), ('Transmission', 'Automatic'), ('Based in', 'Glasgow'), ('Price', 'From £349')],
         gallery=seq('RR-', 23, pad=2), desc='Hire the Rolls-Royce Ghost with a chauffeur in Glasgow and Central Scotland. Up to 4 passengers, 6.6L V12, from £349 per journey.'),
    dict(slug='bentley-flying-spur', name='Bentley Flying Spur', make='Bentley', model='Flying Spur', range='VIP range · New', new=True, price='299', pax='Up to 3', engine='6.0L W12', engine_l='Petrol',
         line='Up to 3 passengers · 6.0L W12', form='Bentley Flying Spur', card='bentley-fs-01', hero='bentley-fs-01', cta='bentley-fs-03',
         headline='Quiet <em>confidence.</em>',
         p1="Finished in Beluga Black with a contrasting silver bonnet and roof, the Flying Spur is luxury that doesn't need to raise its voice. A 6.0-litre W12 delivers effortless, near-silent performance.",
         p2='Inside: full leather, heated electric seats, individual climate control and a premium sound system. Every detail considered, every journey unhurried. Where the Ghost announces an arrival, the Flying Spur simply elevates one.',
         best=['Discreet VIP and executive transfers', 'Weddings with a quieter kind of elegance', 'Business travel for guests who value understatement', 'Milestone occasions and anniversaries'],
         specs=[('Make and model', 'Bentley Flying Spur'), ('Passengers', 'Up to 3'), ('Engine', '6.0L W12 petrol'), ('Transmission', 'Automatic'), ('Based in', 'Glasgow'), ('Price', 'From £299')],
         gallery=seq('bentley-fs-', 8, pad=2), desc='Hire the Bentley Flying Spur with a chauffeur in Glasgow and Central Scotland. Up to 3 passengers, 6.0L W12, from £299 per journey.'),
    dict(slug='mercedes-g63', name='Mercedes G-Wagon', make='Mercedes', model='G-Wagon', range='VIP range', price='199', pax='4', engine='G63 AMG', engine_l='Petrol, 4x4',
         line='4 passengers · 2023 · Petrol', form='Mercedes G-Wagon', card='g63-3', hero='g63-3', cta='g63-hero',
         headline='The statement <em>arrival.</em>',
         p1="There's no mistaking a G63 AMG pulling up. Bold, commanding and unmistakably premium, this is the vehicle for clients who want their arrival to make an impression: a red-carpet event, a high-profile meeting, or a night out that needs to start on the right note.",
         p2='Inside, the cabin is finished to the standard the outside promises: premium leather, climate control and a smooth automatic drive that makes every journey feel effortless. Immaculately kept.',
         best=['VIP transport and high-profile arrivals', 'Corporate events and gala dinners', 'Airport transfers with maximum presence', 'Birthdays, anniversaries and proposals'],
         specs=[('Make and model', 'Mercedes G-Wagon (G63 AMG)'), ('Passengers', '4'), ('Fuel', 'Petrol'), ('Transmission', 'Automatic'), ('Drive', '4x4'), ('Based in', 'Glasgow'), ('Price', 'From £199')],
         gallery=['g63-hero'] + seq('g63-', 5, 2) + seq('gallery-g63-', 12), desc='Hire the Mercedes G-Wagon (G63 AMG) with a chauffeur in Glasgow and Central Scotland. 4 passengers, from £199 per journey.'),
    dict(slug='mercedes-maybach', name='Mercedes Maybach', make='Mercedes', model='Maybach', range='VIP range', price='199', pax='Up to 8', engine='2022', engine_l='Diesel, automatic',
         line='Up to 8 passengers · 2022 · Diesel', form='Mercedes Maybach', card='maybach-hero', hero='maybach-hero', cta='maybach-3',
         headline='The rear cabin <em>experience.</em>',
         p1='The Maybach is built for the journey, not just the arrival. With seats for up to eight, it is the choice for people who want the experience to begin the moment the doors close: privacy, space and comfort that make travel time part of the occasion.',
         p2='Finished throughout in premium materials with a smooth diesel automatic drive, it is as at home on long journeys as on short transfers, and with room for eight it suits groups who want to travel together.',
         best=['Weddings: the bridal party or VIP guests', 'Birthdays, anniversaries, hen and stag', 'Long-distance journeys in total comfort', 'Corporate and VIP group transport'],
         specs=[('Make and model', 'Mercedes Maybach'), ('Year', '2022'), ('Passengers', 'Up to 8'), ('Fuel', 'Diesel'), ('Transmission', 'Automatic'), ('Based in', 'Glasgow'), ('Price', 'From £199')],
         gallery=seq('maybach-', 5, 2) + seq('gallery-maybach-', 22), desc='Hire the Mercedes Maybach with a chauffeur in Glasgow and Central Scotland. Up to 8 passengers, from £199 per journey.'),
    dict(slug='audi-sq7', name='Audi SQ7', make='Audi', model='SQ7', range='VIP range', price='149', pax='Up to 6', engine='2023', engine_l='Diesel, automatic',
         line='Up to 6 passengers · 2023 · Diesel', form='Audi SQ7', card='sq7-hero', hero='sq7-hero', cta='sq7-2',
         headline='Performance <em>and presence.</em>',
         p1="The Audi SQ7 brings the comfort and refinement clients expect from a VIP vehicle together with the sharper edge of Audi's performance engineering. Luxury without losing the sense of drive.",
         p2='With seats for up to six and a smooth diesel automatic, the SQ7 handles airport transfers and longer corporate journeys with equal ease: spacious, quiet and finished to a premium standard throughout.',
         best=['Corporate travel and executive transfers', 'Airport runs for small groups', 'Golf days and private tours', 'Events and concerts'],
         specs=[('Make and model', 'Audi SQ7'), ('Year', '2023'), ('Passengers', 'Up to 6'), ('Fuel', 'Diesel'), ('Transmission', 'Automatic'), ('Based in', 'Glasgow'), ('Price', 'From £149')],
         gallery=seq('sq7-', 5, 2) + seq('gallery-sq7-', 11), desc='Hire the Audi SQ7 with a chauffeur in Glasgow and Central Scotland. Up to 6 passengers, from £149 per journey.'),
]
CAR = {c['slug']: c for c in CARS}

RANGES = [
    dict(slug='executive', name='Executive range', tag='Executive range', price='89', line='V-Class, C-Class and Cayenne S', card='executive-hero', hero='executive-hero',
         title='Premium comfort, <em>without the VIP price.</em>',
         intro='Three vehicles that bring real premium quality to every journey: spacious inside, smooth automatic drives, and the same attention to detail as our VIP range. Ideal for airport transfers, corporate travel and everyday journeys that deserve a little more.',
         desc='Mercedes V-Class, Mercedes C-Class and Porsche Cayenne S with a chauffeur in Central Scotland. Premium comfort from £89 per journey.',
         gallery=seq('gallery-executive-', 17),
         vehicles=[
             dict(name='Mercedes C-Class', img='cclass-hero', price='89', form='Mercedes C-Class', facts=['Saloon', 'Automatic', 'Based in Scotland'],
                  text='The classic executive saloon: refined, comfortable and discreet. Perfect for one or two travellers who want a premium experience for business meetings, airport runs, or a smart arrival without the size of an SUV.'),
             dict(name='Porsche Cayenne S', img='cayenne-hero', price='99', form='Porsche Cayenne S', facts=['4 passengers', '2016', 'Diesel', 'Automatic'],
                  text="A real performance SUV that doesn't ask you to choose between comfort and character. The Cayenne S brings a sportier edge to executive travel, for clients who like a car with real pedigree alongside premium comfort."),
             dict(name='Mercedes V-Class', img='vclass-hero', price='89', form='Mercedes V-Class', facts=['Up to 7 passengers', 'Diesel', 'Automatic'],
                  text="Spacious, smooth and built for groups who don't want to compromise on comfort. With room for seven, the V-Class is a favourite for families, small groups and airport transfers where luggage space matters as much as legroom."),
         ]),
    dict(slug='group', name='Mini buses', tag='Mini buses', price='79', line='Groups, proms, hen and stag', card='minibus-hero', hero='group-hero',
         title='Group travel, <em>done properly.</em>',
         intro='From hen dos and proms to airport groups and corporate outings, the whole group travels together. Same standard of service, same attention to detail, just more seats.',
         desc='Mini bus hire with a driver in Central Scotland for hen and stag parties, proms, weddings and airport groups. Plus a wheelchair accessible minibus with a rear lift.',
         gallery=seq('gallery-group-', 27),
         vehicles=[
             dict(name='Mini bus', img='minibus-hero', price='99', form='', facts=['8 seats', 'Diesel', 'Manual', 'Central Scotland'],
                  text='Our 8-seat mini bus is the go-to for hen and stag parties, weddings and any occasion where the group needs to travel together. One pick-up, one drop-off, nobody left behind.'),
             dict(name='Wheelchair accessible minibus', img='transit-wheelchair-01', price='', form='Wheelchair Accessible Minibus', facts=['Up to 8 passengers', 'Rear loading lift', 'Diesel', 'Manual'],
                  text='Fitted with a rear-loading wheelchair lift and secure fittings, so wheelchair users and their group travel together. No transfers, no lifting, nobody left behind.'),
         ]),
]

HERO_REEL = [('RR-hero', 'Rolls-Royce Ghost at night by the river in Glasgow'), ('g63-3', 'G-Wagon on a Glasgow street at night'),
             ('corporate', 'Three vehicles with red underglow by the marina'), ('bentley-fs-01', 'Bentley Flying Spur outside the City Chambers at night'),
             ('maybach-hero', 'The Maybach under the street lights')]

SHORT_QUOTES = [('Had the cork popping as soon as we got in', 'Lynne, Burnside'), ('At least ten plus stars', 'Ann, Blantyre'),
                ('VIP package for our daughter’s 21st. Couldn’t fault it', 'Fiona, Irvine'), ('A true gentleman and a great business', 'Bailey, Hamilton'),
                ('Stress free, hassle free, professional and affordable', 'Steven, Burnbank'), ('You start as a customer but end up a personal friend', 'A regular')]

SERVICES = [
    dict(id='airport', title='Airport <em>transfers.</em>', title_plain='Airport transfers', img='airport', occasion='Airport Transfer', short='All UK airports, flight tracking, meet and greet.',
         text="We track your flight, not the clock, so whether you land early or late we'll be there. Door to door to and from any UK airport, with help with your luggage.",
         chips=['Flight tracking', 'Meet and greet', 'All UK airports', 'Door to door'], link=('/airport-prices/', 'Airport transfer prices')),
    dict(id='weddings', title='Wedding <em>chauffeur.</em>', title_plain='Weddings', img='wedding', occasion='Wedding', short='VIP to standard, several stops, your whole day planned.',
         text='From the bridal party to VIP guests, we plan around your whole day: several stops, precise timing, and a vehicle that suits the occasion. One less thing to think about.',
         chips=['Multiple stops', 'Full day planning', 'VIP to standard', 'Decorated on request']),
    dict(id='vip', title='VIP <em>transport.</em>', title_plain='VIP transport', img='vip', occasion='Other', short='Discreet, high-profile, champagne on arrival.',
         text='For high-profile clients and corporate occasions where discretion and presentation matter. Champagne on arrival, a vehicle to match the moment, and service that is discreet, secure and focused on you.',
         chips=['Discreet and secure', 'Champagne on arrival', 'VIP range vehicles', 'High-profile clients']),
    dict(id='golf', title='Golf <em>days.</em>', title_plain='Golf days', img='golf', occasion='Golf Day', short="Scotland's finest courses, with local knowledge.",
         text="To and from Scotland's finest courses, with local knowledge that means no time lost finding the place. A relaxed way to arrive, and an even more relaxed way home.",
         chips=['Local course knowledge', 'Relaxed transfers', 'Group options']),
    dict(id='events', title='Concerts <em>and events.</em>', title_plain='Concerts and events', img='concert', occasion='Concert / Event', short='Arrive in style, skip the parking, get home safely.',
         text="Arrive in style, skip the parking and get home safely. We work around your event with flexible pick-ups: whenever the night ends, we're ready.",
         chips=['No parking stress', 'Flexible pick-up', 'Safe journey home']),
    dict(id='tours', title='Private <em>tours.</em>', title_plain='Private tours', img='tours', occasion='Private Tour', short="Central Scotland's landmarks and hidden gems.",
         text="Explore Central Scotland's landmarks and hidden gems on an itinerary built around you. Half day or full day, we plan the route and do the driving. You enjoy the view.",
         chips=['Bespoke itineraries', 'Local landmarks', 'Hidden gems', 'Full or half day']),
    dict(id='corporate', title='Corporate <em>travel.</em>', title_plain='Corporate travel', img='corporate', occasion='Corporate Travel', short='Executives and teams, punctual, account work.',
         text='Reliable, punctual transport for executives and teams, meeting to meeting, with time to prepare or work in between. Account bookings for businesses that need transport they can rely on.',
         chips=['Account work', 'Punctuality guaranteed', 'Executive vehicles', 'Meeting to meeting']),
    dict(id='proms', title='Proms <em>and parties.</em>', title_plain='Proms and parties', img='prom', occasion='Prom', short='Glow sticks, drinks, confetti. An entrance to remember.',
         text='Group outings made memorable, from school proms to birthdays. We tailor the vehicle and the extras: glow sticks, drinks, confetti cannons and an entrance that gets the night started.',
         chips=['Groups up to 8', 'Extras to suit', 'Memorable entrances']),
]

REVIEWS = [
    ("At least ten plus stars. The owner of this company is an absolute gentleman. The executive drinks package was worth every penny. I can't wait to rebook for my next special event.", 'Ann Callahan', 'Blantyre'),
    ('Cannot recommend Kennedy Executive Travel enough. Walked out the airport and they were right there, no faffing about. Will not use any other company having used them.', 'Naomi Smith', 'Strathaven'),
    ('Booked for a party transport and got a VIP upgrade on arrival, completely unexpected and made the whole night feel special. Brilliant service from start to finish.', 'Michelle Collins', 'East Kilbride'),
    ("Booked the VIP package for my daughter's 21st, absolutely incredible. Drinks, presentation, everything was perfect. Couldn't fault a single thing about the night.", 'Fiona McDonald', 'Irvine'),
    ("Changed the pick up time at very short notice for my friend's 60th, no issue at all. Great selection of drinks, more than we asked for. Already provisionally rebooked for a Blackpool Christmas trip.", 'Gayle Lyndsay', 'Cambuslang'),
    ("Drinks supplied, great vibe in the car, and a true gentleman behind the wheel. Made the night feel like an occasion before we'd even got there.", 'Bailey Welsh', 'Hamilton'),
    ('Used for an airport transfer ahead of our family holiday to Spain. Smooth, on time, and completely stress-free. Exactly what you want before a flight.', 'Lyndsay Hynes', 'Blantyre'),
    ('Our flight dates kept changing due to weather and they accommodated every single change without any hassle. Airport transfer sorted, no stress, even with all the disruption.', 'Stephen Smith', 'Springburn, Glasgow'),
    ("5 star, 100% VIP treatment from start to finish. Lovely extra touches that you just don't get anywhere else. Highly recommend for any special occasion.", 'Glenn Jamieson', 'Blantyre'),
    ("Cork popping as soon as we got in. Absolute luxury from the moment we sat down. First time booking and won't be the last, can't wait for our next journey.", 'Lynne Glen', 'Burnside'),
    ('Booked for my P7 leavers prom: glow sticks, prosecco, confetti cannon, the lot. Photos came out amazing. Made the whole night unforgettable for the kids.', 'Sharlene Freeburn', 'Hamilton'),
    ('This was a return booking for us. Used them before for a family holiday abroad and came back without hesitation. Consistent, reliable, exactly as good the second time.', 'Leighann Scott', 'Hamilton'),
    ('Needed to change the pick up time and location at short notice for a Glasgow collection, no problem at all. Easy to deal with and on time as promised.', 'Shona McAlevery', 'Easterhouse'),
    ("Booked for my father-in-law's wedding day and they went over and above what we expected. Made a really special day even more memorable. Couldn't have asked for more.", 'Brian Scotland', 'Easterhouse'),
    ("Used them for our airport transfer ahead of a Disneyland Paris holiday with the kids. Stress free, hassle free, professional and affordable. Couldn't ask for more before a family trip.", 'Steven Gibson', 'Burnbank'),
    ('Travelling in comfort and luxury, that’s exactly what we got. The car was spotless, the journey was smooth, and it set the tone for the whole evening.', 'Marc Baird', 'Hillhouse'),
    ("Booked 5 buses for my sister's hen do. Coordinating that many vehicles could have been a nightmare but it was effortless. Brilliant service throughout the whole weekend.", 'Siphie McAskill', 'Bishopton'),
    ('Used for our honeymoon transport with multiple pickup points across the day. Every single one ran smoothly and on time. A genuinely lovely way to start married life.', 'George & Susan McCkenahan', 'Hamilton'),
    ("Impeccable service from booking right through to drop off. We've already recommended Kennedy Executive Travel to several friends and wouldn't hesitate to use them again ourselves.", 'David & Yvonne', 'Craigneuk'),
]

SANTA_STEPS = [
    ('The Elves arrive', 'Your doorbell rings. The Elves are there to collect the children and walk them to the magical vehicle.'),
    ('The Grotto opens', "The Rudolph-themed vehicle is waiting. The automatic door opens to reveal Santa's Grotto inside."),
    ('Meet Santa', 'The children meet Father Christmas himself: a real, full VIP meet and greet.'),
    ('Post your letter', "Children post their letter straight into Santa's post box on the vehicle."),
    ('Story time', 'Santa reads a Christmas story with the children inside the Grotto.'),
    ('Sing along', 'Christmas songs with Santa and the Elves: a proper festive sing-along.'),
    ('The wish list', 'Children tell Santa their Christmas wish list directly. No middleman required.'),
    ('Photos', 'Plenty of time for photos with Santa and the Elves, memories to keep.'),
    ('Naughty or nice?', 'Every child gets a personalised Naughty or Nice certificate from Santa.'),
    ('The gifts', "Reindeer dust, hot chocolate, a candy cane and Santa's gold chocolate coin for every child."),
    ('The Grinch!', 'The Grinch chases the children back inside, trying to steal their treats. Optional.'),
]
SANTA_GALLERY = seq('gallery-santa-', 38)

AIRPORTS = [
    dict(id='glasgow', name='Glasgow', standard=[('1 to 4 passengers', '49'), ('5 to 8 passengers', '69')], vip=[('1 to 4 passengers', '149'), ('5 to 8 passengers', '199')]),
    dict(id='edinburgh', name='Edinburgh / Prestwick', standard=[('1 to 4 passengers', '79'), ('5 to 8 passengers', '89')], vip=[('1 to 4 passengers', '199'), ('5 to 8 passengers', '199')]),
    dict(id='manchester', name='Manchester', standard=[('1 to 4 passengers', '299'), ('5 to 8 passengers', '449')], vip=[('1 to 4 passengers', '599'), ('5 to 8 passengers', '699')]),
    dict(id='liverpool', name='Liverpool', standard=[('1 to 4 passengers', '299'), ('5 to 8 passengers', '449')], vip=[('1 to 4 passengers', '599'), ('5 to 8 passengers', '699')]),
]

PRIVACY_HTML = '''
<p class="mute">Last updated: June 2026</p>
<p>Kennedy Executive Travel ("we", "us", "our") is committed to protecting your privacy. This policy explains what information we collect, how we use it, and the choices you have.</p>
<h2>Information we collect</h2>
<p>When you make an enquiry or booking through this website, we may collect:</p>
<ul><li>Your name, phone number and email address</li><li>Journey details: pick-up and drop-off locations, dates, times and passenger numbers</li><li>Any additional information you choose to give, such as special requests</li></ul>
<p>We do not collect payment information through this website. Any payments are arranged directly between you and us.</p>
<h2>How we use your information</h2>
<p>We use the information you provide to:</p>
<ul><li>Respond to your enquiry and confirm bookings</li><li>Plan and deliver the journey you've asked for</li><li>Contact you about your booking, including changes or updates</li></ul>
<p>We do not sell, rent, or share your information with third parties for marketing purposes.</p>
<h2>How we store your information</h2>
{{STORE}}
<h2>Cookies and analytics</h2>
<p>This website does not use tracking cookies. We may use privacy-friendly analytics (such as Umami) to understand general visitor numbers. This does not collect any personally identifiable information.</p>
<h2>Your rights</h2>
<p>Under UK GDPR, you have the right to access, correct, or ask us to delete any personal information we hold about you. To make a request, contact us at <a href="mailto:kennedyexecutivetravel@gmail.com">kennedyexecutivetravel@gmail.com</a>.</p>
<h2>Contact us</h2>
<p>If you have any questions about this policy or how we handle your information, get in touch:<br>Email: <a href="mailto:kennedyexecutivetravel@gmail.com">kennedyexecutivetravel@gmail.com</a><br>Phone: <a href="tel:+447961834904">07961 834 904</a></p>
<h2>Changes to this policy</h2>
<p>We may update this policy from time to time. Any changes will be posted on this page with a new revision date.</p>
'''

# Homepage showroom: the VIP cars, in the order they hang in the 3D hall. The executive range and minibuses follow in a normal section.
SHOWROOM = ['rolls-royce', 'bentley-flying-spur', 'mercedes-g63', 'mercedes-maybach', 'audi-sq7']

# Where website bookings go. One switch, then run build.py:
#   'classic': the site's own form. Each request is emailed to Kennedy (FormSubmit) AND added to the Kennedy dispatch app,
#              exactly as on the old site, so nothing changes for him.
#   'trips':   the TRIPS booking form, framed on the page. Requests land only in his TRIPS account.
BOOKING = 'classic'
TRIPS_FORM = 'https://trips.getpresented.co.uk/b/kennedy-executive-travel'
PRIVACY_STORE = {
    'classic': '<p>Enquiries sent through this website go directly to our email address through a secure third-party form service (FormSubmit.co), and into the booking apps we use to arrange journeys, including TRIPS by getPresented. We keep enquiry and booking information only as long as needed to fulfil your booking and for our own records.</p>',
    'trips': '<p>Booking requests sent through this website go into our booking app, TRIPS by getPresented., so we can reply and arrange your journey. When you type an address into the form, the text you type may be sent to Google to suggest matching addresses. We keep enquiry and booking information only as long as needed to fulfil your booking and for our own records.</p>',
}
