from __future__ import annotations

KPOP_ARTISTS = {
    "BTS", "BLACKPINK", "JENNIE", "LISA", "JISOO", "ROSE", "ROSÉ",
    "NewJeans", "IVE", "aespa", "TWICE", "ITZY", "Red Velvet", "SEVENTEEN",
    "TOMORROW X TOGETHER", "TXT", "EXO", "NCT", "NCT U", "NCT DREAM", "NCT 127",
    "LE SSERAFIM", "BABYMONSTER", "ENHYPEN", "Stray Kids", "STAYC", "KISS OF LIFE",
    "GFRIEND", "IU", "Jin", "Jungkook", "Jung Kook", "V", "Jimin", "Agust D", "SUGA",
    "D.O.", "SOYOU", "WINNER", "SECRET NUMBER", "Hearts2Hearts", "HUNTR/X", "KATSEYE",
    "ZEROBASEONE", "EXO-CBX", "BLACKPINK", "BTS", "Raiden", "Red Velvet", "Karina", "KARINA"
}

INDONESIAN_POP_ARTISTS = {
    "For Revenge", "Feby Putri", "Hindia", "Nadin Amizah", "Anggi Marito", "Raim Laode",
    "Last Child", "Tulus", "Virgoun", "Pamungkas", "Lyodra", "Juicy Luicy",
    "Nadhif Basalamah", "Vierra", ".Feast", "Feast", "Andra & The Backbone",
    "Batas Senja", "Suara Kayu", "Mahalini", "Yura Yunita", "Sheila On 7",
    "Dewa 19", "Dewa", "Fiersa Besari", "Idgitaf", "Tiara Andini", "Ziva Magnolya",
    "Rizky Febian", "Arsy Widianto", "Rony Parulian", "Budi Doremi", "Kahitna",
    "Kerispatih", "Afgan", "Aruma", "Naykilla", "Geisha", "Soegi Bornean",
    "Meiska", "Fabio Asher", "Banda Neira", "Hivi!", "HIVI!", "NaFF", "Nidji",
    "Judika", "Yovie & Nuno", "Yovie Widianto", "Dygta", "Aan Story", "TheOvertunes",
    "MALIQ & D'Essentials", "MALIQ & D’Essentials", "Salma Salsabil", "Rossa", "Pasto",
    "Radja", "Adera", "Andmesh", "Rich Brian", "NIKI", "JKT48", "Iwan Fals",
    "Jaz", "Prince Poetiray", "Mahen", "Acha Septriasa", "The Rain", "Kapthenpurek",
    "Fadhilah Intan", "Diskoria", "Efek Rumah Kaca", "Kunto Aji", "Ardhito Pramono",
    "Payung Teduh", "Dendi Nata", "Prinsa Mandagie", "Denny Caknan", "NDX A.K.A.",
    "Toton Caribo", "Woro Widowati", "Via Vallen", "Armada", "Haico", "Ekhsan",
    "MikkyZia", "Float", "Ten2Five", "Ada Band", "Melly Goeslaw", "Isyana Sarasvati"
}

OVERRIDES = {
    "JKT48": "Indonesian Pop",
    "NIKI": "Indonesian Pop",
    "Rich Brian": "Indonesian Pop",
    "HUNTR/X": "KPOP",  
    "KATSEYE": "KPOP",
    "Hearts2Hearts": "KPOP",
}

def normalize_artist_name(artist: str) -> str:
    artist = str(artist).strip()
    for sep in [" (w/", " feat.", " ft.", " featuring ", " & "]:
        if sep in artist:
            artist = artist.split(sep)[0].strip()
    return artist

def label_genre(artist: str) -> str:
    artist_clean = normalize_artist_name(artist)
    if artist_clean in OVERRIDES:
        return OVERRIDES[artist_clean]
    if artist_clean in KPOP_ARTISTS:
        return "KPOP"
    if artist_clean in INDONESIAN_POP_ARTISTS:
        return "Indonesian Pop"
    return "Other"
