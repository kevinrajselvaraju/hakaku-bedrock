"""Does the file picker find each law file from a plain question? Calls Bedrock, so run it by hand.

    python evals/pick_recall.py          # needs short-lived SSO credentials in the shell
    python evals/pick_recall.py police tenancy

A miss usually means the file's first heading does not say what people would ask: the picker sees only that.
"""
import contextlib
import io
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend"))

# file: (English, Bahasa Malaysia). Plain words, no Act names, as a person would type them.
QUESTIONS = {
    "adoption": ("We want to legally adopt the child we have been raising.", "Kami mahu ambil anak angkat secara sah."),
    "animals_dogs": ("My neighbour's dog bit my son.", "Anjing jiran menggigit anak saya."),
    "anti_trafficking": ("My friend was brought here for a job, then locked in and forced to work.", "Kawan saya dibawa untuk bekerja, kemudian dikurung dan dipaksa bekerja."),
    "arms": ("Can I keep an air rifle or a replica pistol at home?", "Bolehkah saya simpan senapang angin atau pistol tiruan di rumah?"),
    "bills_of_exchange": ("A customer's cheque to me bounced.", "Cek daripada pelanggan saya tidak laku."),
    "births_deaths": ("I did not register my baby's birth in time.", "Saya lewat mendaftarkan kelahiran bayi saya."),
    "business_registration": ("Do I need to register my small online shop?", "Perlukah saya daftarkan kedai dalam talian kecil saya?"),
    "child_act": ("A child next door is being beaten by a parent.", "Kanak-kanak jiran saya dipukul oleh ibu bapanya."),
    "child_care_centres": ("I look after other people's children at home for a fee.", "Saya menjaga anak orang lain di rumah dengan bayaran."),
    "child_employment": ("My 14 year old wants to work part time at a shop.", "Anak saya 14 tahun mahu kerja sambilan di kedai."),
    "civil_law": ("My father was killed because of a careless driver and we want compensation.", "Ayah saya maut kerana pemandu cuai dan kami mahu ganti rugi."),
    "commissions_enquiry": ("I was summoned as a witness before a royal commission.", "Saya dipanggil menjadi saksi di suruhanjaya siasatan diraja."),
    "computer_crimes": ("Someone hacked into my social media account.", "Seseorang menggodam akaun media sosial saya."),
    "consumer": ("The shop sold me a faulty washing machine and refuses a refund.", "Kedai jual mesin basuh rosak dan enggan pulangkan wang."),
    "contracts": ("I was pressured into signing an agreement with a heavy penalty.", "Saya didesak menandatangani perjanjian dengan penalti berat."),
    "control_of_supplies": ("A shop refuses to sell me subsidised cooking oil.", "Kedai enggan menjual minyak masak bersubsidi kepada saya."),
    "courts_judicature": ("I lost my court case and want to appeal.", "Saya kalah kes mahkamah dan mahu merayu."),
    "dangerous_drugs": ("My brother was arrested with drugs and we want bail.", "Abang saya ditahan kerana dadah dan kami mahu ikat jamin."),
    "debtors_act": ("I have a court judgment against me and may be jailed for the debt.", "Ada penghakiman hutang terhadap saya dan saya takut dipenjara."),
    "defamation": ("Someone posted lies about me and I want to sue.", "Seseorang menyebarkan fitnah tentang saya dan saya mahu saman."),
    "destitute_persons": ("An officer took a homeless man to a welfare home.", "Pegawai membawa seorang gelandangan ke rumah kebajikan."),
    "distress": ("My landlord wants to seize my belongings for unpaid rent.", "Tuan rumah mahu sita barang saya kerana sewa tertunggak."),
    "divorce_non_muslim": ("We are not Muslim and I want a divorce and custody.", "Kami bukan Islam dan saya mahu bercerai serta hak jagaan anak."),
    "domestic_violence": ("My husband hits me and I am afraid.", "Suami saya memukul saya dan saya takut."),
    "drug_dependants": ("My son failed a urine test and may be sent for rehabilitation.", "Anak saya gagal ujian air kencing dan mungkin dihantar ke pusat pemulihan."),
    "education": ("My child has not been enrolled in primary school.", "Anak saya belum didaftarkan di sekolah rendah."),
    "employment_peninsular": ("My employer in Selangor has not paid my salary.", "Majikan saya di Selangor belum bayar gaji."),
    "epf_socso": ("My boss deducts EPF but never pays it in.", "Majikan potong KWSP tetapi tidak mencarumnya."),
    "extraterritorial_offences": ("Can I be charged in Malaysia for something done overseas?", "Bolehkah saya didakwa di Malaysia atas perbuatan di luar negara?"),
    "fire_services": ("Our building has a blocked fire exit.", "Pintu keluar kebakaran bangunan kami terhalang."),
    "food_act": ("I bought food with a misleading label and it made me sick.", "Saya beli makanan berlabel mengelirukan lalu jatuh sakit."),
    "gig_workers": ("The delivery app deactivated my rider account.", "Aplikasi penghantaran menyahaktifkan akaun rider saya."),
    "government_contracts": ("Who can sign a supply contract for a government department?", "Siapa boleh menandatangani kontrak bekalan bagi jabatan kerajaan?"),
    "government_proceedings": ("I want to sue the government for what its officer did.", "Saya mahu saman kerajaan atas perbuatan pegawainya."),
    "guardianship": ("Who becomes guardian of my nephew now his parents have died?", "Siapa jadi penjaga anak saudara saya selepas ibu bapanya meninggal?"),
    "hire_purchase": ("The bank wants to repossess my car because I missed instalments.", "Bank mahu tarik kereta saya kerana tertunggak ansuran."),
    "housing": ("The developer delivered my new house late.", "Pemaju lewat menyerahkan rumah baru saya."),
    "housing_developers": ("Is this housing developer licensed, and where does my deposit money go?", "Adakah pemaju ini berlesen, dan ke mana wang pembeli disimpan?"),
    "human_tissues": ("My late mother wanted to donate her organs.", "Arwah ibu saya mahu menderma organ."),
    "immigration": ("My visa has expired and I am still in Malaysia.", "Visa saya sudah tamat tetapi saya masih di Malaysia."),
    "industrial_relations_unions": ("Our company refuses to recognise our union.", "Syarikat enggan mengiktiraf kesatuan kami."),
    "inheritance": ("My father died without a will and we are not Muslim.", "Ayah meninggal tanpa wasiat dan kami bukan Islam."),
    "insurance": ("The insurance company rejected my claim.", "Syarikat insurans menolak tuntutan saya."),
    "communications_multimedia": ("Someone keeps sending me offensive messages online.", "Seseorang asyik menghantar mesej jelik kepada saya dalam talian."),
    "customs_travellers": ("Customs at the airport seized goods from my bag.", "Kastam di lapangan terbang merampas barang dalam beg saya."),
    "election_offences": ("Someone offered me money to vote for a candidate.", "Ada orang tawar wang supaya saya undi seorang calon."),
    "electronic_commerce": ("Is a contract agreed by email or online click binding?", "Adakah kontrak yang dipersetujui melalui e-mel atau klik dalam talian sah?"),
    "minor_offences": ("Someone pasted posters on my wall without asking.", "Orang menampal poster di dinding saya tanpa izin."),
    "official_secrets": ("I was given a government document marked secret.", "Saya diberi dokumen kerajaan bertanda rahsia."),
    "poisons": ("A shop sells pharmacy-only medicine without a pharmacist.", "Kedai menjual ubat terkawal tanpa ahli farmasi."),
    "private_employment_agencies": ("A job agent took a large fee and gave me no job.", "Ejen pekerjaan ambil bayaran besar tetapi tiada kerja diberi."),
    "sedition": ("I am being investigated for sedition over a post.", "Saya disiasat kerana menghasut melalui satu hantaran."),
    "workers_housing": ("The workers' quarters on our estate are filthy and have no clean water.", "Rumah pekerja di ladang kami kotor dan tiada air bersih."),
    "islamic_family": ("I want to claim nafkah after divorce in Kuala Lumpur Syariah court.", "Saya mahu tuntut nafkah selepas cerai di mahkamah syariah Kuala Lumpur."),
    "jpj_aes": ("I got a speed camera summons and my licence may be suspended.", "Saya dapat saman kamera had laju dan lesen mungkin digantung."),
    "land_peninsular": ("Someone is trying to sell the land I paid for and I want a caveat.", "Orang cuba jual tanah yang saya sudah bayar dan saya mahu masukkan kaveat."),
    "land_sabah_sarawak": ("A company is clearing our native customary land in Sarawak.", "Syarikat menebang di tanah adat kami di Sarawak."),
    "legal_aid": ("I cannot afford a lawyer.", "Saya tidak mampu upah peguam."),
    "legal_profession": ("My lawyer overcharged me and I want to complain.", "Peguam saya mengenakan bayaran berlebihan dan saya mahu mengadu."),
    "legitimacy": ("We married after our child was born. Is the child now legitimate?", "Kami berkahwin selepas anak lahir. Adakah anak itu kini sah taraf?"),
    "limitation": ("The debt is eight years old. Is it too late to sue?", "Hutang sudah lapan tahun. Sudah terlambatkah untuk menyaman?"),
    "local_government": ("The council seized my stall for trading without a licence.", "Majlis perbandaran merampas gerai saya kerana berniaga tanpa lesen."),
    "lotteries": ("Our school wants to run a charity raffle.", "Sekolah kami mahu adakan cabutan bertuah amal."),
    "maintenance_non_muslim": ("My husband left and pays nothing for our children. We are not Muslim.", "Suami tinggalkan kami dan tidak beri nafkah anak. Kami bukan Islam."),
    "medicines_advertisement": ("An advertisement claims a pill cures diabetes.", "Iklan mendakwa sejenis pil menyembuhkan kencing manis."),
    "mental_health": ("My brother has a serious mental illness and may be admitted to hospital against his will.", "Abang saya sakit mental teruk dan mungkin dimasukkan ke hospital tanpa kerelaannya."),
    "migrant_workers": ("I am a foreign worker and my employer keeps my passport.", "Saya pekerja asing dan majikan menyimpan pasport saya."),
    "moneylenders": ("An Ah Long is harassing my family.", "Ah Long mengganggu keluarga saya."),
    "national_language": ("Must this court document be in Bahasa Malaysia?", "Mestikah dokumen mahkamah ini dalam Bahasa Malaysia?"),
    "neighbours": ("My neighbour makes loud noise every night.", "Jiran saya membuat bising setiap malam."),
    "notaries": ("I need a document certified for use overseas.", "Saya perlu dokumen disahkan untuk kegunaan di luar negara."),
    "oaths": ("Must I swear on a holy book when giving evidence?", "Wajibkah saya bersumpah dengan kitab suci semasa memberi keterangan?"),
    "online_safety": ("A harmful post about my child stays up on a social media platform.", "Kandungan berbahaya tentang anak saya masih ada di platform media sosial."),
    "orang_asli_land": ("Our Orang Asli village land in Pahang is being taken.", "Tanah kampung Orang Asli kami di Pahang diambil."),
    "osha": ("My workplace is unsafe and a machine has no guard.", "Tempat kerja saya tidak selamat dan mesin tiada pengadang."),
    "partnership": ("My business partner took money from our partnership.", "Rakan kongsi mengambil wang perkongsian kami."),
    "passports_act": ("What happens if I leave the country without showing my passport?", "Apa jadi jika saya keluar negara tanpa menunjukkan pasport?"),
    "patents": ("Someone copied the machine I invented.", "Seseorang meniru mesin ciptaan saya."),
    "pawnbrokers": ("The pawnshop says my gold is forfeited.", "Pajak gadai kata emas saya sudah luput."),
    "pdpa": ("A company shared my personal details without consent.", "Syarikat berkongsi maklumat peribadi saya tanpa izin."),
    "penal_code_fraud_defamation": ("I am accused of cheating a business partner and may be charged.", "Saya dituduh menipu rakan niaga dan mungkin didakwa."),
    "pensions": ("My late husband was a government servant. Can I get his pension?", "Arwah suami penjawat awam. Bolehkah saya dapat pencennya?"),
    "police": ("The police arrested my brother last night.", "Polis menangkap abang saya malam tadi."),
    "presumption_survivorship": ("A couple died in one crash and nobody knows who died first. Who inherits?", "Suami isteri maut serentak dan tidak diketahui siapa mati dahulu. Siapa mewarisi?"),
    "private_healthcare": ("A private hospital overcharged me and ignored my complaint.", "Hospital swasta mengenakan caj berlebihan dan mengabaikan aduan saya."),
    "probate_administration": ("I am named executor in my aunt's will. What now?", "Saya dinamakan wasi dalam wasiat emak saudara. Apa perlu dibuat?"),
    "public_authorities": ("How long do I have to sue the local council for my injury?", "Berapa lama tempoh untuk saya saman majlis tempatan atas kecederaan?"),
    "public_order": ("Police declared our area a proclaimed area with a curfew.", "Kawasan kami diisytiharkan dan dikenakan perintah berkurung."),
    "registration_adoptions": ("We raised a child for years with no court order and want it registered.", "Kami pelihara anak bertahun-tahun tanpa perintah mahkamah dan mahu daftarkannya."),
    "sabah_labour": ("My employer in Kota Kinabalu dismissed me.", "Majikan saya di Kota Kinabalu memecat saya."),
    "sale_of_goods": ("I paid for goods but the seller never delivered, who bears the loss?", "Saya bayar barang tetapi penjual tidak hantar, siapa tanggung kerugian?"),
    "sarawak_labour": ("My employer in Kuching has not paid overtime.", "Majikan saya di Kuching tidak bayar kerja lebih masa."),
    "scams": ("I transferred money to a scammer this morning.", "Saya pindahkan wang kepada penipu pagi tadi."),
    "sexual_harassment": ("A colleague keeps touching me and sending sexual messages.", "Rakan sekerja asyik menyentuh saya dan menghantar mesej lucah."),
    "small_claims": ("A friend owes me RM3,000 and I want to claim without a lawyer.", "Kawan berhutang RM3,000 dan saya mahu tuntut tanpa peguam."),
    "small_estates": ("When is the hearing for our small estate petition and who must attend?", "Bagaimana perbicaraan petisyen harta pusaka kecil kami dan siapa mesti hadir?"),
    "societies": ("Our residents' club committee is not holding elections.", "Jawatankuasa persatuan penduduk tidak mengadakan pemilihan."),
    "specific_relief": ("I want the court to force the seller to complete the sale.", "Saya mahu mahkamah paksa penjual menyempurnakan jualan."),
    "statutory_declarations": ("I need to make a statutory declaration for a lost document.", "Saya perlu buat akuan berkanun untuk dokumen hilang."),
    "strata": ("The condo management is charging unfair maintenance fees.", "Pengurusan kondo mengenakan caj penyelenggaraan tidak adil."),
    "street_collections": ("Someone is collecting donations door to door. Is that allowed?", "Ada orang kutip derma dari rumah ke rumah. Bolehkah?"),
    "street_drainage_building": ("My neighbour built an extension without approval.", "Jiran membina tambahan rumah tanpa kelulusan."),
    "tenancy": ("My landlord will not return my deposit.", "Tuan rumah enggan pulangkan deposit saya."),
    "town_planning": ("I object to a new development next to my house.", "Saya mahu bantah pembangunan baru di sebelah rumah."),
    "trade_marks": ("Another shop is using my brand name and logo.", "Kedai lain menggunakan jenama dan logo saya."),
    "trade_unions": ("Can my employer stop us from going on strike?", "Bolehkah majikan halang kami mogok?"),
    "traffic": ("I had a road accident and the other driver ran off.", "Saya kemalangan jalan raya dan pemandu lain lari."),
    "trustees_incorporation": ("Our temple committee wants its trustees incorporated to hold land.", "Jawatankuasa tokong mahu pemegang amanah diperbadankan untuk memegang tanah."),
}


def main(only):
    import app

    missing = sorted(set(app.FILE_TITLES) - set(QUESTIONS))
    if missing:
        print("No question yet for:", ", ".join(missing))
    misses = total = 0
    for name in sorted(only or QUESTIONS):
        for lang, text in zip(("en", "ms"), QUESTIONS[name]):
            log = io.StringIO()
            with contextlib.redirect_stdout(log):
                picked = app.pick_files(text, "unsure")
            if "pick_error" in log.getvalue():  # the fallback set would look like a hit
                print("call failed:", log.getvalue().strip())
                return 2
            total += 1
            if name not in picked:
                misses += 1
                print(f"MISS {name} ({lang}): got {', '.join(picked)}")
    print(f"{total - misses}/{total} found")
    return 1 if misses or missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
