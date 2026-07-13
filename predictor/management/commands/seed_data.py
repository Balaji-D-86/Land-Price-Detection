"""
Seed data command for Land Price Detection System.
Run with:  python manage.py seed_data

Populates:
  - 40 LandData records (reference dataset for predictions)
  - 12 LandListing records (gallery)
"""
from django.core.management.base import BaseCommand
from predictor.models import LandData, LandListing


class Command(BaseCommand):
    help = 'Load sample land price dataset and listings'

    def handle(self, *args, **kwargs):
        self.stdout.write('🌱 Seeding Land Price database...\n')

        LandData.objects.all().delete()
        LandListing.objects.all().delete()

        # ── 40 LandData records ───────────────────────────────────────────
        # Format: (location, size_sqyd, type, road, school, hosp, mkt, hwy, dist_km, price_₹)
        land_records = [
            # ─── Hyderabad ───────────────────────────────────────────────
            ('Banjara Hills, Hyderabad',     200, 'residential',  True,  True,  True,  True,  False, 3,   9_000_000),
            ('Banjara Hills, Hyderabad',     300, 'commercial',   True,  True,  True,  True,  True,  3,  18_000_000),
            ('Jubilee Hills, Hyderabad',     250, 'residential',  True,  True,  True,  True,  False, 5,   8_500_000),
            ('Jubilee Hills, Hyderabad',     150, 'residential',  True,  False, True,  True,  False, 5,   6_000_000),
            ('Kondapur, Hyderabad',          400, 'residential',  True,  True,  False, True,  True,  12,  6_000_000),
            ('Kondapur, Hyderabad',          500, 'commercial',   True,  True,  True,  True,  True,  12, 12_500_000),
            ('Gachibowli, Hyderabad',        300, 'commercial',   True,  True,  True,  True,  True,  15, 15_000_000),
            ('Gachibowli, Hyderabad',        200, 'residential',  True,  True,  False, True,  False, 15,  5_400_000),
            ('Secunderabad, Hyderabad',      180, 'residential',  True,  True,  True,  True,  False, 8,   5_000_000),
            ('Kukatpally, Hyderabad',        350, 'residential',  True,  True,  False, True,  True,  18,  4_200_000),
            ('Shamshabad, Hyderabad',       1000, 'agricultural', False, False, False, False, True,  30,  1_500_000),
            ('Shamshabad, Hyderabad',        600, 'industrial',   True,  False, False, False, True,  30,  9_000_000),
            # ─── Mumbai ──────────────────────────────────────────────────
            ('Andheri, Mumbai',              100, 'residential',  True,  True,  True,  True,  True,  10, 15_000_000),
            ('Andheri, Mumbai',              200, 'commercial',   True,  True,  True,  True,  True,  10, 40_000_000),
            ('Bandra, Mumbai',               120, 'residential',  True,  True,  True,  True,  False, 6,  25_000_000),
            ('Navi Mumbai',                  300, 'residential',  True,  True,  True,  True,  True,  20,  9_000_000),
            ('Thane, Mumbai',                250, 'residential',  True,  True,  False, True,  True,  25,  6_250_000),
            ('Panvel, Mumbai',              2000, 'agricultural', False, False, False, False, True,  45,  2_000_000),
            # ─── Bengaluru ────────────────────────────────────────────────
            ('Whitefield, Bengaluru',        300, 'residential',  True,  True,  True,  True,  True,  20,  7_500_000),
            ('Koramangala, Bengaluru',       200, 'commercial',   True,  True,  True,  True,  False, 8,  16_000_000),
            ('Jayanagar, Bengaluru',         250, 'residential',  True,  True,  True,  True,  False, 10,  7_000_000),
            ('Electronic City, Bengaluru',   400, 'commercial',   True,  True,  False, True,  True,  30, 12_000_000),
            ('Sarjapur, Bengaluru',          500, 'residential',  True,  True,  False, True,  True,  25,  5_000_000),
            ('Anekal, Bengaluru',           3000, 'agricultural', False, False, False, False, True,  40,  1_800_000),
            # ─── Delhi NCR ─────────────────────────────────────────────
            ('Dwarka, Delhi',               250, 'residential',  True,  True,  True,  True,  True,  18,  8_750_000),
            ('Saket, Delhi',                150, 'commercial',   True,  True,  True,  True,  False, 12, 22_500_000),
            ('Noida Sector 62',             300, 'commercial',   True,  True,  True,  True,  True,  25, 10_500_000),
            ('Gurgaon Sector 56',           200, 'residential',  True,  True,  True,  True,  True,  30,  9_000_000),
            ('Greater Noida',               500, 'residential',  True,  True,  False, True,  True,  40,  5_500_000),
            ('Gurgaon Industrial Area',     800, 'industrial',   True,  False, False, False, True,  35, 14_400_000),
            # ─── Chennai ──────────────────────────────────────────────
            ('Anna Nagar, Chennai',          200, 'residential',  True,  True,  True,  True,  False, 8,   8_000_000),
            ('OMR, Chennai',                300, 'commercial',   True,  True,  True,  True,  True,  15, 10_500_000),
            ('Velachery, Chennai',          200, 'residential',  True,  True,  True,  True,  True,  12,  6_000_000),
            ('Tambaram, Chennai',           350, 'residential',  True,  True,  False, True,  True,  22,  4_200_000),
            ('Sriperumbudur, Chennai',     2000, 'industrial',   True,  False, False, False, True,  45, 12_000_000),
            # ─── Pune ─────────────────────────────────────────────────
            ('Koregaon Park, Pune',         200, 'residential',  True,  True,  True,  True,  False, 6,   7_000_000),
            ('Hinjewadi, Pune',             300, 'commercial',   True,  True,  False, True,  True,  20,  9_000_000),
            ('Wakad, Pune',                 250, 'residential',  True,  True,  False, True,  True,  18,  4_500_000),
            ('Chakan, Pune',               1500, 'industrial',   True,  False, False, False, True,  35, 10_500_000),
            ('Baramati, Pune',             5000, 'agricultural', False, False, False, False, False, 70,  1_500_000),
        ]

        created = 0
        for row in land_records:
            (loc, size, ltype, road, school, hosp, mkt, hwy, dist, price) = row
            LandData.objects.create(
                location=loc, land_size=size, land_type=ltype,
                road_access=road, near_school=school, near_hospital=hosp,
                near_market=mkt, near_highway=hwy,
                distance_from_city=dist, price=price,
            )
            created += 1

        self.stdout.write(f'  ✓ Created {created} LandData records')

        # ── 12 LandListing records ────────────────────────────────────────
        listings_data = [
            {
                'title':        'Prime Residential Plot – Banjara Hills',
                'location':     'Banjara Hills, Hyderabad',
                'area':         200,
                'land_type':    'residential',
                'price':        9_000_000,
                'road_access':  True,
                'description':  'Well-developed area with all amenities. Close to schools, hospitals and shopping centres. North-facing corner plot with wide road access.',
                'is_featured':  True,
                'contact_number': '9876543210',
            },
            {
                'title':        'Commercial Plot Near IT Hub – Gachibowli',
                'location':     'Gachibowli, Hyderabad',
                'area':         300,
                'land_type':    'commercial',
                'price':        15_000_000,
                'road_access':  True,
                'description':  'Excellent commercial opportunity next to major IT parks. High footfall, excellent connectivity. Ideal for showroom or office building.',
                'is_featured':  True,
                'contact_number': '9876543211',
            },
            {
                'title':        'Residential Plot – Whitefield, Bengaluru',
                'location':     'Whitefield, Bengaluru',
                'area':         300,
                'land_type':    'residential',
                'price':        7_500_000,
                'road_access':  True,
                'description':  'Gated community plot in the heart of Whitefield. BMRDA approved layout. 30-ft road access. Near international schools.',
                'is_featured':  True,
                'contact_number': '9876543212',
            },
            {
                'title':        'Agricultural Land – Baramati, Pune',
                'location':     'Baramati, Pune',
                'area':         5000,
                'land_type':    'agricultural',
                'price':        1_500_000,
                'road_access':  False,
                'description':  'Fertile black soil agricultural land with borewell facility. Suitable for sugarcane, grape or vegetable cultivation.',
                'is_featured':  True,
                'contact_number': '9876543213',
            },
            {
                'title':        'Industrial Plot – Chakan Industrial Zone',
                'location':     'Chakan, Pune',
                'area':         1500,
                'land_type':    'industrial',
                'price':        10_500_000,
                'road_access':  True,
                'description':  'MIDC approved industrial plot. Adjacent to major manufacturing units. 40-ft wide road access with power sub-station nearby.',
                'is_featured':  True,
                'contact_number': '9876543214',
            },
            {
                'title':        'Luxury Residential Site – Bandra, Mumbai',
                'location':     'Bandra, Mumbai',
                'area':         120,
                'land_type':    'residential',
                'price':        25_000_000,
                'road_access':  True,
                'description':  'Premium location in Bandra West. Walking distance to Linking Road. Build your dream home in Mumbai\'s most sought-after suburb.',
                'is_featured':  True,
                'contact_number': '9876543215',
            },
            {
                'title':        'Commercial Plot – Anna Nagar, Chennai',
                'location':     'Anna Nagar, Chennai',
                'area':         200,
                'land_type':    'commercial',
                'price':        8_000_000,
                'road_access':  True,
                'description':  'Corner plot on main road with excellent visibility. Suitable for hotel, restaurant or medical centre. All clearances available.',
                'is_featured':  False,
                'contact_number': '9876543216',
            },
            {
                'title':        'Residential Plot – Dwarka, Delhi',
                'location':     'Dwarka, Delhi',
                'area':         250,
                'land_type':    'residential',
                'price':        8_750_000,
                'road_access':  True,
                'description':  'DDA approved plot in sector 12. Metro station within 1 km. School, hospital and market all within 2 km radius.',
                'is_featured':  False,
                'contact_number': '9876543217',
            },
            {
                'title':        'IT Corridor Commercial Plot – OMR Chennai',
                'location':     'OMR, Chennai',
                'area':         300,
                'land_type':    'commercial',
                'price':        10_500_000,
                'road_access':  True,
                'description':  'Prime location on Old Mahabalipuram Road. Surrounded by IT companies and residential townships. Ideal for commercial development.',
                'is_featured':  False,
                'contact_number': '9876543218',
            },
            {
                'title':        'Affordable Plot – Tambaram, Chennai',
                'location':     'Tambaram, Chennai',
                'area':         350,
                'land_type':    'residential',
                'price':        4_200_000,
                'road_access':  True,
                'description':  'Affordable residential plot in fast-growing Tambaram. Near railway station. Patta document available. Clear title property.',
                'is_featured':  False,
                'contact_number': '9876543219',
            },
            {
                'title':        'Agricultural Land – Shamshabad, Hyderabad',
                'location':     'Shamshabad, Hyderabad',
                'area':         1000,
                'land_type':    'agricultural',
                'price':        1_500_000,
                'road_access':  False,
                'description':  'Agricultural land near Hyderabad airport. Future development potential. Canal water irrigation available.',
                'is_featured':  False,
                'contact_number': '9876543220',
            },
            {
                'title':        'Residential Plot – Koramangala, Bengaluru',
                'location':     'Koramangala, Bengaluru',
                'area':         200,
                'land_type':    'residential',
                'price':        8_000_000,
                'road_access':  True,
                'description':  'South-facing corner plot in Block 5. Well-connected to all parts of Bengaluru. BDA approved layout with all utilities.',
                'is_featured':  False,
                'contact_number': '9876543221',
            },
        ]

        for l in listings_data:
            LandListing.objects.create(**l)

        self.stdout.write(f'  ✓ Created {len(listings_data)} LandListing records')
        self.stdout.write(self.style.SUCCESS(
            f'\n✅ Seeding complete!\n'
            f'   📊 {created} LandData records\n'
            f'   🏡 {len(listings_data)} LandListings\n\n'
            f'   Visit: http://localhost:8000\n'
            f'   Admin: http://localhost:8000/admin/\n'
        ))
