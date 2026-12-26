"""KSSM Form 4 and Form 5 chapter lists, by subject.

Chapter titles follow the KPM KSSM textbooks. For Bahasa Melayu and English the
list is SPM skill areas instead, since those exams test skills rather than chapters.
PAPERS says which SPM paper (from SPM 2021) each question type matches.
"""

_BM_SKILLS = [
    "Tatabahasa: Morfologi (golongan kata, imbuhan, kata majmuk)",
    "Tatabahasa: Sintaksis (binaan ayat, frasa, ragam ayat)",
    "Tatabahasa: Penyuntingan (kesalahan ejaan, istilah dan tatabahasa)",
    "Bahasa Melayu Standard (teks klasik ke bahasa Melayu moden)",
    "Peribahasa, simpulan bahasa dan kosa kata",
    "Pemahaman petikan umum",
    "Rumusan",
    "Karangan respons terhad",
    "Karangan respons terbuka",
    "KOMSAS: Puisi tradisional (pantun, syair, gurindam, seloka)",
    "KOMSAS: Puisi moden (sajak)",
    "KOMSAS: Prosa tradisional dan cerpen",
    "KOMSAS: Drama",
    "KOMSAS: Novel",
]

_EN_SKILLS = [
    "Reading: short texts (notices, messages, adverts)",
    "Reading: longer texts (articles, stories, reports)",
    "Reading: cloze and gapped text",
    "Writing: short message or note",
    "Writing: email or letter",
    "Writing: article",
    "Writing: review",
    "Writing: report",
    "Writing: story",
]

CHAPTERS: dict[str, dict[str, list[str]]] = {
    "Bahasa Melayu": {"Form 4": _BM_SKILLS, "Form 5": _BM_SKILLS},
    "English": {"Form 4": _EN_SKILLS, "Form 5": _EN_SKILLS},
    "Sejarah": {
        "Form 4": [
            "Bab 1: Warisan Negara Bangsa",
            "Bab 2: Kebangkitan Nasionalisme",
            "Bab 3: Konflik Dunia dan Pendudukan Jepun di Negara Kita",
            "Bab 4: Era Peralihan Kuasa British di Negara Kita",
            "Bab 5: Persekutuan Tanah Melayu 1948",
            "Bab 6: Ancaman Komunis dan Perisytiharan Darurat",
            "Bab 7: Usaha ke Arah Kemerdekaan",
            "Bab 8: Pilihan Raya",
            "Bab 9: Perlembagaan Persekutuan Tanah Melayu 1957",
            "Bab 10: Pemasyhuran Kemerdekaan",
        ],
        "Form 5": [
            "Bab 1: Kedaulatan Negara",
            "Bab 2: Perlembagaan Persekutuan",
            "Bab 3: Raja Berperlembagaan dan Demokrasi Berparlimen",
            "Bab 4: Sistem Persekutuan",
            "Bab 5: Pembentukan Malaysia",
            "Bab 6: Cabaran Selepas Pembentukan Malaysia",
            "Bab 7: Membina Kesejahteraan Negara",
            "Bab 8: Membina Kemakmuran Negara",
            "Bab 9: Dasar Luar Malaysia",
            "Bab 10: Kecemerlangan Malaysia di Persada Dunia",
        ],
    },
    "Pendidikan Islam": {
        "Form 4": [
            "Al-Quran: Pelajaran 1 - Surah Al-An'am",
            "Al-Quran: Pelajaran 2 - Surah Al-Kahfi (ayat 101-110)",
            "Al-Quran: Pelajaran 3 - Hukum Tajwid",
            "Al-Quran: Pelajaran 4 - Larangan Rasuah (Surah Al-Baqarah)",
            "Al-Quran: Pelajaran 5 - Memahami Sunnatullah (Surah Ali Imran)",
            "Al-Quran: Pelajaran 6 - Larangan Mempersendakan Agama (Surah Al-An'am)",
            "Al-Quran: Pelajaran 7 - Dakwah Pemacu Kemajuan (Surah Fussilat)",
            "Hadis: Pelajaran 8 - Hindari Dosa-dosa Besar",
            "Hadis: Pelajaran 9 - Kemuliaan Berdikari",
            "Akidah: Pelajaran 10 - Allah SWT Maha Pembalas dan Maha Perkasa",
            "Akidah: Pelajaran 11 - Perkara yang Membatalkan Iman",
            "Akidah: Pelajaran 12 - Hindari Ajaran Sesat",
            "Fiqh: Pelajaran 13 - Haji dan Umrah",
            "Fiqh: Pelajaran 14 - Sembelihan",
            "Fiqh: Pelajaran 15 - Korban dan Aqiqah",
            "Fiqh: Pelajaran 16 - Muamalat Islam",
            "Fiqh: Pelajaran 17 - Solat Sunat Dhuha dan Solat Sunat Gerhana",
            "Sirah: Pelajaran 18 - Kerajaan Khulafa al-Rasyidin",
            "Sirah: Pelajaran 19 - Kerajaan Umaiyah",
            "Sirah: Pelajaran 20 - Kerajaan Abbasiyah",
            "Sirah: Pelajaran 21 - Keunggulan Tokoh Empat Mazhab",
            "Akhlak: Pelajaran 22 - Bersikap Benar Menjauhkan Kemunafikan",
            "Akhlak: Pelajaran 23 - Khauf dan Raja'",
            "Akhlak: Pelajaran 24 - Adab terhadap Orang Sakit dan Orang Kurang Upaya",
            "Akhlak: Pelajaran 25 - Wasatiyah Menjamin Kecemerlangan Ummah",
        ],
        "Form 5": [
            "Al-Quran: Pelajaran 1 - Surah At-Taubah (ayat 128-129)",
            "Al-Quran: Pelajaran 2 - Surah Al-Hasyr (ayat 21-24)",
            "Al-Quran: Pelajaran 3 - Hukum Tajwid: Bacaan Ra', Wakaf dan Ibtida'",
            "Al-Quran: Pelajaran 4 - Ciri-ciri Mukmin Berjaya (Surah Al-Mukminun, ayat 1-11)",
            "Al-Quran: Pelajaran 5 - Memahami Keutamaan dalam Tindakan (Surah At-Taubah, ayat 19-20)",
            "Al-Quran: Pelajaran 6 - Kepelbagaian Bangsa dalam Islam (Surah Al-Hujurat, ayat 13)",
            "Hadis: Pelajaran 7 - Setiap Orang ialah Pemimpin",
            "Hadis: Pelajaran 8 - Tujuh Golongan yang Mendapat Naungan Allah SWT",
            "Akidah: Pelajaran 9 - Allah SWT Maha Mengawasi dan Maha Menyaksikan",
            "Akidah: Pelajaran 10 - Akidah Ahli Sunnah Wal Jamaah",
            "Fiqh: Pelajaran 11 - Solat Sunat Istikharah dan Solat Sunat Tasbih",
            "Fiqh: Pelajaran 12 - Perkahwinan",
            "Fiqh: Pelajaran 13 - Isu-isu dalam Perkahwinan",
            "Fiqh: Pelajaran 14 - Pengurusan Harta Selepas Kematian (Wasiat dan Faraid)",
            "Fiqh: Pelajaran 15 - Jenayah dalam Islam",
            "Sirah: Pelajaran 16 - Kerajaan Uthmaniyah",
            "Sirah: Pelajaran 17 - Keunggulan Tokoh Islam",
            "Akhlak: Pelajaran 18 - Tawaduk Menzahirkan Kesucian Jiwa",
            "Akhlak: Pelajaran 19 - Istiqamah Jalan Menuju Mujahadah",
            "Akhlak: Pelajaran 20 - Alam Sekitar Penenang Minda",
            "Akhlak: Pelajaran 21 - Sifat Mazmumah Meracuni Hati",
        ],
    },
    "Pendidikan Moral": {
        "Form 4": [
            "Unit 1: Norma Masyarakat Pemangkin Kesejahteraan",
            "Unit 2: Peribadi Mulia Hiasan Diri",
            "Unit 3: Prinsip Keadilan dan Keprihatinan dalam Membuat Keputusan",
            "Unit 4: Penggunaan Teknologi Maklumat dan Komunikasi secara Beretika",
            "Unit 5: Mantap Integriti Mantaplah Jati Diri",
            "Unit 6: Keluarga Berintegriti Keluarga Disegani",
            "Unit 7: Berperikemanusiaan Membentuk Masyarakat Sejahtera",
            "Unit 8: Hak dan Tanggungjawab Warganegara",
            "Unit 9: Perpaduan Masyarakat Asas Kemakmuran Negara",
            "Unit 10: Pengurusan Perbelanjaan secara Beretika",
            "Unit 11: Keunikan Rakyat Malaysia",
            "Unit 12: Kedaulatan Negara Tanggungjawab Bersama",
        ],
        "Form 5": [
            "Unit 1: Norma Masyarakat Global Membentuk Keharmonian Sejagat",
            "Unit 2: Ukir Nama di Mata Dunia, Jati Diri Berpisah Tiada",
            "Unit 3: Kerohanian Membentuk Individu Bermoral",
            "Unit 4: Penggunaan Sumber dan Penyebaran Maklumat demi Kesejahteraan Sejagat",
            "Unit 5: Integriti Pemacu Kecemerlangan Organisasi",
            "Unit 6: Pembangunan Negara Bertunjangkan Integriti",
            "Unit 7: Berperikemanusiaan Pemangkin Kesejahteraan Global",
            "Unit 8: Penglibatan Diri Peneraju Komuniti",
            "Unit 9: Kerjasama Masyarakat Global",
            "Unit 10: Pengurusan Kewangan secara Beretika Menjamin Keharmonian Hidup",
            "Unit 11: Malaysia Unggul di Mata Dunia",
            "Unit 12: Malaysia dalam Hubungan Antarabangsa",
        ],
    },
    "Mathematics (Matematik)": {
        "Form 4": [
            "1: Quadratic Functions and Equations in One Variable / Fungsi dan Persamaan Kuadratik dalam Satu Pemboleh Ubah",
            "2: Number Bases / Asas Nombor",
            "3: Logical Reasoning / Penaakulan Logik",
            "4: Operations on Sets / Operasi Set",
            "5: Network in Graph Theory / Rangkaian dalam Teori Graf",
            "6: Linear Inequalities in Two Variables / Ketaksamaan Linear dalam Dua Pemboleh Ubah",
            "7: Graphs of Motion / Graf Gerakan",
            "8: Measures of Dispersion for Ungrouped Data / Sukatan Serakan Data Tak Terkumpul",
            "9: Probability of Combined Events / Kebarangkalian Peristiwa Bergabung",
            "10: Consumer Mathematics: Financial Management / Matematik Pengguna: Pengurusan Kewangan",
        ],
        "Form 5": [
            "1: Variation / Ubahan",
            "2: Matrices / Matriks",
            "3: Consumer Mathematics: Insurance / Matematik Pengguna: Insurans",
            "4: Consumer Mathematics: Taxation / Matematik Pengguna: Percukaian",
            "5: Congruency, Enlargement and Combined Transformations / Kekongruenan, Pembesaran dan Gabungan Transformasi",
            "6: Ratios and Graphs of Trigonometric Functions / Nisbah dan Graf Fungsi Trigonometri",
            "7: Measures of Dispersion for Grouped Data / Sukatan Serakan Data Terkumpul",
            "8: Mathematical Modeling / Pemodelan Matematik",
        ],
    },
    "Additional Mathematics (Matematik Tambahan)": {
        "Form 4": [
            "1: Functions / Fungsi",
            "2: Quadratic Functions / Fungsi Kuadratik",
            "3: Systems of Equations / Sistem Persamaan",
            "4: Indices, Surds and Logarithms / Indeks, Surd dan Logaritma",
            "5: Progressions / Janjang",
            "6: Linear Law / Hukum Linear",
            "7: Coordinate Geometry / Geometri Koordinat",
            "8: Vectors / Vektor",
            "9: Solution of Triangles / Penyelesaian Segi Tiga",
            "10: Index Numbers / Nombor Indeks",
        ],
        "Form 5": [
            "1: Circular Measure / Sukatan Membulat",
            "2: Differentiation / Pembezaan",
            "3: Integration / Pengamiran",
            "4: Permutation and Combination / Pilih Atur dan Gabungan",
            "5: Probability Distribution / Taburan Kebarangkalian",
            "6: Trigonometric Functions / Fungsi Trigonometri",
            "7: Linear Programming / Pengaturcaraan Linear",
            "8: Kinematics of Linear Motion / Kinematik Gerakan Linear",
        ],
    },
    "Physics (Fizik)": {
        "Form 4": [
            "1: Measurement / Pengukuran",
            "2: Force and Motion I / Daya dan Gerakan I",
            "3: Gravitation / Kegravitian",
            "4: Heat / Haba",
            "5: Waves / Gelombang",
            "6: Light and Optics / Cahaya dan Optik",
        ],
        "Form 5": [
            "1: Force and Motion II / Daya dan Gerakan II",
            "2: Pressure / Tekanan",
            "3: Electricity / Elektrik",
            "4: Electromagnetism / Keelektromagnetan",
            "5: Electronics / Elektronik",
            "6: Nuclear Physics / Fizik Nuklear",
            "7: Quantum Physics / Fizik Kuantum",
        ],
    },
    "Chemistry (Kimia)": {
        "Form 4": [
            "1: Introduction to Chemistry / Pengenalan kepada Kimia",
            "2: Matter and the Atomic Structure / Jirim dan Struktur Atom",
            "3: The Mole Concept, Chemical Formula and Equation / Konsep Mol, Formula dan Persamaan Kimia",
            "4: The Periodic Table of Elements / Jadual Berkala Unsur",
            "5: Chemical Bond / Ikatan Kimia",
            "6: Acid, Base and Salt / Asid, Bes dan Garam",
            "7: Rate of Reaction / Kadar Tindak Balas",
            "8: Manufactured Substances in Industry / Bahan Buatan dalam Industri",
        ],
        "Form 5": [
            "1: Redox Equilibrium / Keseimbangan Redoks",
            "2: Carbon Compound / Sebatian Karbon",
            "3: Thermochemistry / Termokimia",
            "4: Polymer / Polimer",
            "5: Consumer and Industrial Chemistry / Kimia Konsumer dan Industri",
        ],
    },
    "Biology (Biologi)": {
        "Form 4": [
            "1: Introduction to Biology and Laboratory Rules / Pengenalan kepada Biologi dan Peraturan Makmal",
            "2: Cell Biology and Organisation / Biologi Sel dan Organisasi Sel",
            "3: Movement of Substances across a Plasma Membrane / Pergerakan Bahan Merentas Membran Plasma",
            "4: Chemical Composition in a Cell / Komposisi Kimia dalam Sel",
            "5: Metabolism and Enzymes / Metabolisme dan Enzim",
            "6: Cell Division / Pembahagian Sel",
            "7: Cellular Respiration / Respirasi Sel",
            "8: Respiratory Systems in Humans and Animals / Sistem Respirasi dalam Manusia dan Haiwan",
            "9: Nutrition and the Human Digestive System / Nutrisi dan Sistem Pencernaan Manusia",
            "10: Transport in Humans and Animals / Pengangkutan dalam Manusia dan Haiwan",
            "11: Immunity in Humans / Keimunan dalam Manusia",
            "12: Coordination and Response in Humans / Koordinasi dan Gerak Balas dalam Manusia",
            "13: Homeostasis and the Human Urinary System / Homeostasis dan Sistem Urinari Manusia",
            "14: Support and Movement in Humans and Animals / Sokongan dan Pergerakan dalam Manusia dan Haiwan",
            "15: Sexual Reproduction, Development and Growth in Humans and Animals / Pembiakan Seks, Perkembangan dan Pertumbuhan dalam Manusia dan Haiwan",
        ],
        "Form 5": [
            "1: Organisation of Plant Tissues and Growth / Organisasi Tisu Tumbuhan dan Pertumbuhan",
            "2: Leaf Structure and Function / Struktur dan Fungsi Daun",
            "3: Nutrition in Plants / Nutrisi dalam Tumbuhan",
            "4: Transport in Plants / Pengangkutan dalam Tumbuhan",
            "5: Response in Plants / Gerak Balas dalam Tumbuhan",
            "6: Sexual Reproduction in Flowering Plants / Pembiakan Seks dalam Tumbuhan Berbunga",
            "7: Adaptations of Plants in Different Habitats / Penyesuaian Tumbuhan pada Habitat Berbeza",
            "8: Biodiversity / Biodiversiti",
            "9: Ecosystem / Ekosistem",
            "10: Environmental Sustainability / Kelestarian Alam Sekitar",
            "11: Inheritance / Pewarisan",
            "12: Variation / Variasi",
            "13: Genetic Technology / Teknologi Genetik",
        ],
    },
    "Science (Sains)": {
        "Form 4": [
            "1: Safety Measures in the Laboratory / Langkah Keselamatan di dalam Makmal",
            "2: Emergency Help / Bantuan Kecemasan",
            "3: Techniques of Measuring Body Health Parameters / Teknik Mengukur Parameter Kesihatan Badan",
            "4: Green Technology for Environmental Sustainability / Teknologi Hijau dalam Melestarikan Alam",
            "5: Genetics / Genetik",
            "6: Support, Movement and Growth / Sokongan, Pergerakan dan Pertumbuhan",
            "7: Body Coordination / Koordinasi Badan",
            "8: Elements and Substances / Unsur dan Bahan",
            "9: Industrial Chemistry / Kimia Industri",
            "10: Chemicals in Medicine and Health / Kimia dalam Perubatan dan Kesihatan",
            "11: Force and Motion / Daya dan Gerakan",
            "12: Nuclear Energy / Tenaga Nuklear",
        ],
        "Form 5": [
            "1: Microorganisms / Mikroorganisma",
            "2: Nutrition and Food Technology / Nutrisi dan Teknologi Makanan",
            "3: Sustainability of the Environment / Kelestarian Alam Sekitar",
            "4: Rate of Reaction / Kadar Tindak Balas",
            "5: Carbon Compounds / Sebatian Karbon",
            "6: Electrochemistry / Elektrokimia",
            "7: Light and Optics / Cahaya dan Optik",
            "8: Force and Pressure / Daya dan Tekanan",
            "9: Space Technology / Teknologi Angkasa Lepas",
        ],
    },
    "Prinsip Perakaunan (Accounting)": {
        "Form 4": [
            "Modul 1: Pengenalan kepada Perakaunan",
            "Modul 2: Klasifikasi Akaun dan Persamaan Perakaunan",
            "Modul 3: Dokumen Perniagaan sebagai Sumber Maklumat",
            "Modul 4: Buku Catatan Pertama",
            "Modul 5: Lejar",
            "Modul 6: Imbangan Duga",
            "Modul 7: Penyata Kewangan Milikan Tunggal tanpa Pelarasan",
            "Modul 8: Pelarasan pada Tarikh Imbangan dan Penyediaan Penyata Kewangan Milikan Tunggal",
            "Modul 9: Pembetulan Kesilapan",
        ],
        "Form 5": [
            "Modul 1: Analisis dan Tafsiran Penyata Kewangan untuk Membuat Keputusan",
            "Modul 2: Rekod Tak Lengkap",
            "Modul 3: Perakaunan untuk Kawalan Dalaman",
            "Modul 4: Perakaunan untuk Perkongsian",
            "Modul 5: Perakaunan untuk Syarikat Berhad Menurut Syer",
            "Modul 6: Perakaunan untuk Kelab dan Persatuan",
            "Modul 7: Perakaunan Kos",
        ],
    },
    "Ekonomi (Economics)": {
        "Form 4": [
            "Bab 1: Pengenalan kepada Ekonomi (kekurangan, pilihan dan kos lepas; sistem ekonomi)",
            "Bab 2: Pasaran (keseimbangan pasaran; keanjalan harga)",
            "Bab 3: Wang, Bank dan Pendapatan Individu (wang dan bank; pendapatan dan penggunaan pendapatan individu)",
            "Bab 4: Pengeluaran (konsep pengeluaran, kos dan hasil; produktiviti dan eksternaliti)",
        ],
        "Form 5": [
            "Bab 1: Ekonomi dan Kerajaan (peranan kerajaan; penunjuk ekonomi; alat dasar ekonomi)",
            "Bab 2: Malaysia dan Ekonomi Global (globalisasi; perdagangan antarabangsa; imbangan pembayaran; "
            "kadar pertukaran asing)",
        ],
    },
    "Perniagaan (Business)": {
        "Form 4": [
            "Bab 1: Tujuan Perniagaan dan Pemilikan Perniagaan",
            "Bab 2: Trend Semasa dalam Perniagaan",
            "Bab 3: Penetapan Visi, Misi dan Objektif Perniagaan",
            "Bab 4: Bahagian-bahagian Fungsian Utama dalam Organisasi Perniagaan",
        ],
        "Form 5": [
            "Bab 1: Pengurusan Sumber Manusia",
            "Bab 2: Pengurusan Sumber Fizikal dan Teknologi",
            "Bab 3: Sumber Pembiayaan Perniagaan",
            "Bab 4: Penyata Kewangan Perniagaan",
            "Bab 5: Persediaan Menjadi Usahawan",
            "Bab 6: Persediaan Memulakan Perniagaan",
            "Bab 7: Merancang Pengendalian Perniagaan",
        ],
    },
    "Geografi (Geography)": {
        "Form 4": [
            "Bab 1: Arah dan Kedudukan dalam Peta Topografi",
            "Bab 2: Skala, Jarak dan Luas dalam Peta Topografi",
            "Bab 3: Ketinggian dan Keratan Rentas dalam Peta Topografi",
            "Bab 4: Pandang Darat Fizikal dan Pandang Darat Budaya dalam Peta Topografi",
            "Bab 5: Pergerakan Plat Tektonik",
            "Bab 6: Pembentukan dan Kepentingan Batuan",
            "Bab 7: Proses dan Kesan Luluhawa",
            "Bab 8: Proses dan Kesan Gerakan Jisim",
            "Bab 9: Pembentukan dan Kelestarian Sungai",
            "Bab 10: Tindakan Ombak di Pinggir Pantai",
            "Bab 11: Taburan Penduduk Dunia",
            "Bab 12: Pertumbuhan Penduduk Dunia",
            "Bab 13: Migrasi Penduduk",
            "Bab 14: Petempatan",
            "Bab 15: Urbanisasi",
        ],
        "Form 5": [
            "Bab 1: Graf Bar Berganda, Graf Garisan Berganda dan Carta Pai",
            "Bab 2: Foto",
            "Bab 3: Fenomena Cuaca dan Iklim",
            "Bab 4: Cuaca dan Iklim serta Pengaruhnya",
            "Bab 5: Tumbuh-tumbuhan Semula Jadi dan Hidupan Liar",
            "Bab 6: Pemeliharaan dan Pemuliharaan",
            "Bab 7: Sumber Tenaga",
            "Bab 8: Kesan Penerokaan dan Pengurusan Sumber Tenaga",
            "Bab 9: Kegiatan Ekonomi Utama",
            "Bab 10: Kesan Kegiatan Ekonomi terhadap Alam Sekitar",
        ],
    },
    "Sains Komputer (Computer Science)": {
        "Form 4": [
            "Bab 1: Pengaturcaraan",
            "Bab 2: Pangkalan Data",
            "Bab 3: Interaksi Manusia dengan Komputer",
        ],
        "Form 5": [
            "Bab 1: Pengkomputeran",
            "Bab 2: Pangkalan Data Lanjutan",
            "Bab 3: Pengaturcaraan Berasaskan Web",
        ],
    },
}

SUBJECTS = list(CHAPTERS)
FORMS = ["Form 4", "Form 5"]

# SPM format from 2021: (paper with objective items, paper with written answers).
# None = this subject's SPM papers have no objective items, so MCQs are only extra practice.
# ""   = not confirmed, so the app does not name a paper.
PAPERS: dict[str, tuple[str | None, str]] = {
    "Bahasa Melayu": (None, "Kertas 1 & 2"),
    "English": ("Paper 1 (Reading)", "Paper 2 (Writing)"),
    "Sejarah": ("Kertas 1", "Kertas 2"),
    "Pendidikan Islam": (None, "Kertas 1"),
    "Pendidikan Moral": (None, "Kertas 1"),
    "Mathematics (Matematik)": ("Kertas 1", "Kertas 2"),
    "Additional Mathematics (Matematik Tambahan)": (None, "Kertas 1 & 2"),
    "Physics (Fizik)": ("Kertas 1", "Kertas 2"),
    "Chemistry (Kimia)": ("Kertas 1", "Kertas 2"),
    "Biology (Biologi)": ("Kertas 1", "Kertas 2"),
    "Science (Sains)": ("Kertas 1", "Kertas 2"),
    "Prinsip Perakaunan (Accounting)": ("Kertas 1", "Kertas 2"),
    "Ekonomi (Economics)": ("Kertas 1", "Kertas 2"),
    "Perniagaan (Business)": ("Kertas 1", "Kertas 2"),
    "Geografi (Geography)": ("", ""),
    "Sains Komputer (Computer Science)": ("", ""),
}


def objective_label(subject: str) -> str:
    """Short label for MCQ sets, e.g. 'Kertas 1' or 'Extra practice'."""
    paper = PAPERS.get(subject, ("", ""))[0]
    return "Extra practice" if paper is None else paper or "Objective"


def written_label(subject: str) -> str:
    return PAPERS.get(subject, ("", ""))[1] or "Written"


def mcq_task(subject: str) -> str:
    """How the AI should describe the MCQ task for this subject."""
    paper = PAPERS.get(subject, ("", ""))[0]
    if paper is None:
        return ("multiple-choice practice questions. Note: SPM papers for this subject have no objective "
                "items, so test the same syllabus content and skills that the written papers test")
    return f"SPM {paper} style multiple-choice questions" if paper else "SPM style multiple-choice questions"


def written_task(subject: str) -> str:
    paper = PAPERS.get(subject, ("", ""))[1]
    return f"SPM {paper} style" if paper else "SPM style"
