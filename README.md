<h1 align="center">Tafsir API</h1>

<p align="center">
  <img src="https://raw.githubusercontent.com/spa5k/tafsir_api/main/asset/tafsirapi.png" alt="Tafsir API">
</p>

<p align="center">
  <a href="https://www.jsdelivr.com/package/gh/spa5k/tafsir_api"><img src="https://data.jsdelivr.com/v1/package/gh/spa5k/tafsir_api/badge" alt="jsDelivr hits"></a>
  <a href="https://www.jsdelivr.com/package/gh/spa5k/tafsir_api"><img src="https://data.jsdelivr.com/v1/package/gh/spa5k/tafsir_api/badge/rank" alt="jsDelivr rank"></a>
  <a href="https://github.com/spa5k/tafsir_api/releases/latest"><img src="https://img.shields.io/github/v/release/spa5k/tafsir_api" alt="Latest release"></a>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/spa5k/tafsir_api/main/asset/bismilllah.jpg" alt="Bismillah">
</p>

<p align="center"><b>In the name of Allah, the Entirely Merciful, the Especially Merciful, who has guided me to do this work</b></p>

Tafsir API is a free collection of Quran tafsirs as static JSON files. Use it in websites and apps to help people around the world understand the word of God.

## Contents

- [Features](#features)
- [Quick start](#quick-start)
- [Endpoints](#endpoints)
- [Versioning](#versioning)
- [Base URLs](#base-urls)
- [Self-hosting](#self-hosting)
- [Latest release](#latest-release)
- [Editions](#editions)
- [Projects using this API](#projects-using-this-api)
- [Known data issues](#known-data-issues)
- [Text licenses](#text-licenses)
- [Contributing](#contributing)

## Features

- **Free and fast**: static JSON files on public CDNs.
- **No rate limits**: use the API as much as you need.
- **Many languages**: tafsirs in Arabic, English, Urdu, Bengali, Russian and more.
- **123 tafsirs**: 123 different tafsirs, listed in [Editions](#editions).
- **Used in production**: more than 16 million requests each month on jsDelivr. See [Projects using this API](#projects-using-this-api).

## Quick start

Get the list of editions:

```text
https://cdn.jsdelivr.net/gh/spa5k/tafsir_api@v1.3.0/tafsir/editions.json
```

Get the tafsir of one ayah (edition `en-al-jalalayn`, surah 1, ayah 1):

```text
https://cdn.jsdelivr.net/gh/spa5k/tafsir_api@v1.3.0/tafsir/en-al-jalalayn/1/1.json
```

URL structure:

```text
https://cdn.jsdelivr.net/gh/spa5k/tafsir_api@{version}/tafsir/{endpoint}
```

## Endpoints

All paths are relative to `{base}/tafsir`.

| Endpoint | Returns | Example |
| -------- | ------- | ------- |
| `/editions.json` | All editions | [editions.json](https://cdn.jsdelivr.net/gh/spa5k/tafsir_api@v1.3.0/tafsir/editions.json) |
| `/{edition}/{surah}.json` | All ayahs of one surah that have text | [en-al-jalalayn/1.json](https://cdn.jsdelivr.net/gh/spa5k/tafsir_api@v1.3.0/tafsir/en-al-jalalayn/1.json) |
| `/{edition}/{surah}/{ayah}.json` | The tafsir of one ayah | [en-al-jalalayn/1/1.json](https://cdn.jsdelivr.net/gh/spa5k/tafsir_api@v1.3.0/tafsir/en-al-jalalayn/1/1.json) |
| `/{edition}/{surah}/empty_ayahs.json` | The ayahs of one surah that have no text | [en-al-qushairi-tafsir/2/empty_ayahs.json](https://cdn.jsdelivr.net/gh/spa5k/tafsir_api@v1.3.0/tafsir/en-al-qushairi-tafsir/2/empty_ayahs.json) |

An ayah without text has no `{ayah}.json` file, so the request returns 404. Read `empty_ayahs.json` or the surah file to find these ayahs.

## Versioning

- **Production**: pin an exact release tag, for example `@v1.3.0`.
- **Latest data**: use `@main`.
- **Exact snapshot**: use a commit hash.

> ⚠️ **jsDelivr caching warning**: jsDelivr caches release tags with `cache-control: immutable` for up to one year. This is good for pinned tags such as `@v1.3.0`. But a moved major tag such as `@v1` can serve **old cached files** after a release. Purge requests do not fully clear it. On jsDelivr, always pin an exact `vX.Y.Z` tag, or use `@main`. The `@v1` alias works on the other CDNs below, because they resolve tags live.

## Base URLs

| CDN | Base URL | Notes |
| --- | -------- | ----- |
| jsDelivr | `https://cdn.jsdelivr.net/gh/spa5k/tafsir_api@v1.3.0/tafsir` | Pin an exact tag. Fallback domains: `fastly.jsdelivr.net`, `gcore.jsdelivr.net` |
| GitHack | `https://rawcdn.githack.com/spa5k/tafsir_api/main/tafsir` | Dev tier: `raw.githack.com` |
| Statically | `https://cdn.statically.io/gh/spa5k/tafsir_api/main/tafsir` | |
| GitHub | `https://raw.githubusercontent.com/spa5k/tafsir_api/main/tafsir` | |

## Self-hosting

We strongly recommend self-hosting for production apps.

Public CDNs put a third-party cache between your app and the data. jsDelivr can serve stale files for up to a year. Rate limits and outages are outside your control. For production apps, host the data yourself. The dataset is static JSON, so any static host or CDN works, and you set the caching rules.

What to host:

- `tafsir/**` — the tafsir JSON files (this is the API)
- `data/**` — editions list and ayah metadata

Quick start:

```bash
git clone --depth 1 https://github.com/spa5k/tafsir_api.git
cd tafsir_api
```

Then upload the `data/` and `tafsir/` folders to your own static hosting. Any of these works:

- Object storage: Cloudflare R2, S3, Backblaze B2
- Static hosts: Netlify, Cloudflare Pages, GitHub Pages
- Your own server: Nginx, Caddy, or any static file server

Tips:

- Set long cache headers, for example `max-age=86400`. Purge or redeploy when you update the data.
- Keep the folder structure. Clients build URLs as `{base}/tafsir/{edition}/{surah}.json`.

## Latest release

**Current version: [`v1.3.0`](https://github.com/spa5k/tafsir_api/releases/tag/v1.3.0)** (2026-12-27)

```text
https://cdn.jsdelivr.net/gh/spa5k/tafsir_api@v1.3.0/tafsir/editions.json
```

| Version | Date | Changes |
| ------- | ---- | ------- |
| [v1.3.0](https://github.com/spa5k/tafsir_api/releases/tag/v1.3.0) | 2026-12-27 | Corrected 668 ayahs in 12 editions that had misplaced, cut or placeholder text, for example At-Tabari, Al-Baghawi, Ibn Kathir and al-Tahrir wa al-Tanwir. Added the text of the Indonesian Tafsir Jalalayn (non-commercial use only). See [Text licenses](#text-licenses). |
| [v1.2.3](https://github.com/spa5k/tafsir_api/releases/tag/v1.2.3) | 2026-11-15 | Fixed Tahrir wa al-Tanwir 24:9 tashkeel. Bayan-ul-Quran: 43 surah-start ayahs that showed the previous surah's commentary are now empty. English Mukhtasar: 5 ayahs are now empty. Asbab al-Nuzul by al-Wahidi imported again from the source. See [Known data issues](#known-data-issues). |
| [v1.2.2](https://github.com/spa5k/tafsir_api/releases/tag/v1.2.2) | 2026-09-30 | French Mukhtasar QUL update: fixed 79:21 and 10:3. |
| [v1.2.1](https://github.com/spa5k/tafsir_api/releases/tag/v1.2.1) | 2026-09-25 | Added Tafsir Al-Jami' Al-Wajiz (Arabic). Synced QUL exports, with English Ibn Kathir fixes. |
| [v1.2.0](https://github.com/spa5k/tafsir_api/releases/tag/v1.2.0) | 2026-09-13 | Fixed Al-Qurtubi 34:54 and 59:19. Restored English Ibn Kathir 1:1–1:7. |

To get these fixes, change the version in your URLs to the current version. See all versions on the [releases page](https://github.com/spa5k/tafsir_api/releases).

## Editions

| #  | Author Name | ID  | Language Name | Name | Slug | Source |
| -- | ----------- | --- | ------------- | ---- | ---- | ------ |
| 1 | AbdulRahman Bin Hasan Al-Alshaikh | 381 | bengali | Tafsir Fathul Majid | bn-tafisr-fathul-majid | https://quran.com/ |
| 2 | Muhammad al-Tahir Ibn Ashur | 92 | arabic | Tafsir al-Tahrir wa al-Tanwir (quran.com) | ar-tafseer-tanwir-al-miqbas | https://quran.com/ |
| 3 | Sayyid Ibrahim Qutb | 157 | urdu | Fi Zilal al-Quran | ur-tafsir-fe-zalul-quran-syed-qatab | https://quran.com/ |
| 4 | Hafiz Ibn Kathir | 160 | urdu | Tafsir Ibn Kathir | ur-tafseer-ibn-e-kaseer | https://quran.com/ |
| 5 | Dr. Israr Ahmad | 159 | urdu | Tafsir Bayan ul Quran | ur-tafsir-bayan-ul-quran | https://quran.com/ |
| 6 | Maulana Wahid Uddin Khan | 818 | urdu | Tazkirul Quran(Maulana Wahiduddin Khan) | ur-tazkirul-quran | https://quran.com/ |
| 7 | Maulana Wahid Uddin Khan | 817 | english | Tazkirul Quran(Maulana Wahiduddin Khan) | en-tazkirul-quran | https://quran.com/ |
| 8 | Kashf Al-Asrar Tafsir | 109 | english | Kashf Al-Asrar Tafsir | en-kashf-al-asrar-tafsir | https://www.altafsir.com/ |
| 9 | Al Qushairi Tafsir | 108 | english | Al Qushairi Tafsir | en-al-qushairi-tafsir | https://www.altafsir.com/ |
| 10 | Kashani Tafsir | 107 | english | Kashani Tafsir | en-kashani-tafsir | https://www.altafsir.com/ |
| 11 | Tafsir al-Tustari | 93 | english | Tafsir al-Tustari | en-tafsir-al-tustari | https://www.altafsir.com/ |
| 12 | Asbab Al-Nuzul by Al-Wahidi | 86 | english | Asbab Al-Nuzul by Al-Wahidi | en-asbab-al-nuzul-by-al-wahidi | https://www.altafsir.com/ |
| 13 | Tanwîr al-Miqbâs min Tafsîr Ibn ‘Abbâs | 73 | english | Tanwîr al-Miqbâs min Tafsîr Ibn ‘Abbâs | en-tafsir-ibn-abbas | https://www.altafsir.com/ |
| 14 | Al-Jalalayn | 74 | english | Al-Jalalayn | en-al-jalalayn | https://www.altafsir.com/ |
| 15 | Sinhalese Mokhtasar | 453 | sinhala | Sinhalese Mokhtasar | sinhalese-mokhtasar | https://qul.tarteel.ai/resources/tafsir/453 |
| 16 | Tafsir Center for Quranic Studies | 266 | english | English Al-Mukhtasar | en-tafsir-al-mukhtasar | https://qul.tarteel.ai/resources/tafsir/266 |
| 17 | Tafsir As-Saadi | 283 | albanian | Tafsir As-Saadi | sq-saadi | https://qul.tarteel.ai/resources/tafsir/283 |
| 18 | Japanese Abridged Explanation of the Quran | 265 | japanese | Japanese Abridged Explanation of the Quran | japanese-mokhtasar | https://qul.tarteel.ai/resources/tafsir/265 |
| 19 | Russian Al-Mukhtasar | 262 | russian | Russian Al-Mukhtasar | russian-mokhtasar | https://qul.tarteel.ai/resources/tafsir/262 |
| 20 | Bengali Abridged Explanation of the Quran | 267 | bengali | Bengali Abridged Explanation of the Quran | bengali-mokhtasar | https://qul.tarteel.ai/resources/tafsir/267 |
| 21 | Filipino (Tagalog) Al-Mukhtasar in interpreting the Noble Quran | 254 | tagalog | Filipino (Tagalog) Al-Mukhtasar in interpreting the Noble Quran | tagalog-mokhtasar | https://qul.tarteel.ai/resources/tafsir/254 |
| 22 | Tafsir Ibne Kathir | 307 | russian | Tafsir Ibne Kathir | ru-tafsir-ibne-kahtir | https://qul.tarteel.ai/resources/tafsir/307 |
| 23 | Chinese Abridged Explanation of the Quran | 264 | chinese | Chinese Abridged Explanation of the Quran | chinese-mokhtasar | https://qul.tarteel.ai/resources/tafsir/264 |
| 24 | Tafsir Ibne Kathir | 306 | turkish | Tafsir Ibne Kathir | tr-tafsir-ibne-kathir | https://qul.tarteel.ai/resources/tafsir/306 |
| 25 | Asseraj fi Bayan Gharib AlQuran | 250 | arabic | Asseraj fi Bayan Gharib AlQuran | asseraj-fi-bayan-gharib-alquran | https://qul.tarteel.ai/resources/tafsir/250 |
| 26 | Assamese Abridged Explanation of the Quran | 255 | assamese | Assamese Abridged Explanation of the Quran | assamese-mokhtasar | https://qul.tarteel.ai/resources/tafsir/255 |
| 27 | Tafsir Center for Quranic Studies | 251 | arabic | Arabic Al-Mukhtasar in interpreting the Noble Quran | ar-tafsir-al-mukhtasar | https://qul.tarteel.ai/resources/tafsir/251 |
| 28 | Italian Al-Mukhtasar in interpreting the Noble Quran | 253 | italian | Italian Al-Mukhtasar in interpreting the Noble Quran | italian-mokhtasar | https://qul.tarteel.ai/resources/tafsir/253 |
| 29 | Tafsir As-Saadi | 310 | russian | Tafsir As-Saadi | tafsir-as-saadi-russian | https://qul.tarteel.ai/resources/tafsir/310 |
| 30 | Bosnian Abridged Explanation of the Quran | 252 | bosnian | Bosnian Abridged Explanation of the Quran | bosnian-mokhtasar | https://qul.tarteel.ai/resources/tafsir/252 |
| 31 | Malayalam Abridged Explanation of the Quran | 256 | malayalam | Malayalam Abridged Explanation of the Quran | malayalam-mokhtasar | https://qul.tarteel.ai/resources/tafsir/256 |
| 32 | Turkish Al-Mukhtasar in Interpreting the Noble Quran | 258 | turkish | Turkish Al-Mukhtasar in Interpreting the Noble Quran | turkish-mokhtasar | https://qul.tarteel.ai/resources/tafsir/258 |
| 33 | Khmer Abridged Explanation of the Quran | 257 | central khmer | Khmer Abridged Explanation of the Quran | khmer-mokhtasar | https://qul.tarteel.ai/resources/tafsir/257 |
| 34 | French Abridged Explanation of the Quran | 259 | french | French Abridged Explanation of the Quran | french-mokhtasar | https://qul.tarteel.ai/resources/tafsir/259 |
| 35 | Vietnamese Al-Mukhtasar in interpreting the Noble Quran | 261 | vietnamese | Vietnamese Al-Mukhtasar in interpreting the Noble Quran | vietnamese-mokhtasar | https://qul.tarteel.ai/resources/tafsir/261 |
| 36 | Persian Al-Mukhtasar in interpreting the Noble Quran | 263 | persian | Persian Al-Mukhtasar in interpreting the Noble Quran | persian-mokhtasar | https://qul.tarteel.ai/resources/tafsir/263 |
| 37 | Tafsir As-Saadi | 308 | arabic | Tafsir As-Saadi | ar-tafsir-as-saadi | https://qul.tarteel.ai/resources/tafsir/308 |
| 38 | Indoniesua Al-Mukhtasar in Interpreting the Noble Quran | 260 | indonesian | Indoniesua Al-Mukhtasar in Interpreting the Noble Quran | indonesian-mokhtasar | https://qul.tarteel.ai/resources/tafsir/260 |
| 39 | Iraab Al-Muyassar | 504 | arabic | Iraab Al-Muyassar | al-i-rab-al-muyassar | https://qul.tarteel.ai/resources/tafsir/504 |
| 40 | Tafsir As-Saadi - Urdu | 309 | urdu | Tafsir As-Saadi - Urdu | ur-tafsir-as-saadi-urdu | https://qul.tarteel.ai/resources/tafsir/309 |
| 41 | Tafsir As-Saadi - Indonesian | 503 | indonesian | Tafsir As-Saadi - Indonesian | id-tafsir-as-saadi | https://qul.tarteel.ai/resources/tafsir/503 |
| 42 | Tafsir Ibn Abi Zamanin | 499 | arabic | Tafsir Ibn Abi Zamanin | tafsir-ibn-abi-zamanin | https://qul.tarteel.ai/resources/tafsir/499 |
| 43 | Abu Bakr Jabir Al-Jazairi | 507 | arabic | Abu Bakr Jabir Al-Jazairi | abu-bakr-jabir-al-jazairi | https://qul.tarteel.ai/resources/tafsir/507 |
| 44 | I'rab Al Quran li Al Darwish | 506 | arabic | I'rab Al Quran li Al Darwish | i-rab-al-quran-li-al-darwish | https://qul.tarteel.ai/resources/tafsir/506 |
| 45 | Nazam Al-Durar Al-Biqa'i | 498 | arabic | Nazam Al-Durar Al-Biqa'i | nazam-al-durar-al-biqa-i | https://qul.tarteel.ai/resources/tafsir/498 |
| 46 | Tafsir al-Tahrir wa al-Tanwir | 25 | arabic | Tafsir al-Tahrir wa al-Tanwir | ar-tafseer-tahrir-al-tanwir | https://qul.tarteel.ai/resources/tafsir/25 |
| 47 | Hafiz Ibn Kathir | 35 | english | Tafsir Ibn Kathir | en-tafisr-ibn-kathir | https://qul.tarteel.ai/resources/tafsir/35 |
| 48 | Saddi | 24 | arabic | Tafseer Al Saadi - Arabic | ar-tafseer-al-saddi | https://qul.tarteel.ai/resources/tafsir/24 |
| 49 | Saddi | 36 | russian | Tafseer Al Saadi - Russian | ru-tafseer-al-saddi | https://qul.tarteel.ai/resources/tafsir/36 |
| 50 | Hafiz Ibn Kathir | 22 | arabic | Tafsir Ibn Kathir | ar-tafsir-ibn-kathir | https://qul.tarteel.ai/resources/tafsir/22 |
| 51 | Qurtubi | 23 | arabic | Tafseer Al Qurtubi | ar-tafseer-al-qurtubi | https://qul.tarteel.ai/resources/tafsir/23 |
| 52 | Baghawy | 27 | arabic | Tafseer Al-Baghawi | ar-tafsir-al-baghawi | https://qul.tarteel.ai/resources/tafsir/27 |
| 53 | Tafsir Ibn Kathir | 30 | urdu | Tafsir Ibn Kathir | tafseer-ibn-e-kaseer-urdu | https://qul.tarteel.ai/resources/tafsir/30 |
| 54 | Fi Zilal al-Quran | 28 | urdu | Fi Zilal al-Quran | tafsir-fe-zalul-quran-syed-qatab | https://qul.tarteel.ai/resources/tafsir/28 |
| 55 | Tawheed Publication | 31 | bengali | Tafseer ibn Kathir | bn-tafseer-ibn-e-kaseer | https://qul.tarteel.ai/resources/tafsir/31 |
| 56 | Tafsir Bayan ul Quran | 29 | urdu | Tafsir Bayan ul Quran | tafsir-bayan-ul-quran | https://qul.tarteel.ai/resources/tafsir/29 |
| 57 | Waseet | 26 | arabic | Tafsir Al Wasit | ar-tafsir-al-wasit | https://qul.tarteel.ai/resources/tafsir/26 |
| 58 | Mufti Muhammad Shafi | 34 | english | Maarif-ul-Quran | en-tafsir-maarif-ul-quran | https://qul.tarteel.ai/resources/tafsir/34 |
| 59 | المیسر | 38 | arabic | Tafsir Muyassar | ar-tafsir-muyassar | https://qul.tarteel.ai/resources/tafsir/38 |
| 60 | Tafsir Jalalayn | 41 | indonesian | Tafsir Jalalayn | in-tafsir-jalalayn | https://tanzil.net/trans/ |
| 61 | Bayaan Foundation | 32 | bengali | Tafsir Ahsanul Bayaan | bn-tafsir-ahsanul-bayaan | https://qul.tarteel.ai/resources/tafsir/32 |
| 62 | Tafsir Fathul Majid | 39 | bengali | Tafsir Fathul Majid | tafisr-fathul-majid-bn | https://qul.tarteel.ai/resources/tafsir/39 |
| 63 | King Fahd Quran Printing Complex | 33 | bengali | Tafsir Abu Bakr Zakaria | bn-tafsir-abu-bakr-zakaria | https://qul.tarteel.ai/resources/tafsir/33 |
| 64 | Tazkirul Quran(Maulana Wahiduddin Khan) | 42 | english | Tazkirul Quran(Maulana Wahiduddin Khan) | tazkirul-quran-en | https://qul.tarteel.ai/resources/tafsir/42 |
| 65 | Tazkirul Quran(Maulana Wahiduddin Khan) | 43 | urdu | Tazkirul Quran(Maulana Wahiduddin Khan) | tazkiru-quran-ur | https://qul.tarteel.ai/resources/tafsir/43 |
| 66 | Rebar Kurdish Tafsir | 40 | Kurdish | Rebar Kurdish Tafsir | kurd-tafsir-rebar | https://qul.tarteel.ai/resources/tafsir/40 |
| 67 | Al-Muharrar Al-Wajiz Ibn Atiyyah | 509 | arabic | Al-Muharrar Al-Wajiz Ibn Atiyyah | al-muharrar-al-wajiz-ibn-atiyyah | https://qul.tarteel.ai/resources/tafsir/509 |
| 68 | Tabari | 37 | arabic | Tafsir al-Tabari | ar-tafsir-al-tabari | https://qul.tarteel.ai/resources/tafsir/37 |
| 69 | Al-Basit | 511 | arabic | Al-Basit | al-basit | https://qul.tarteel.ai/resources/tafsir/511 |
| 70 | Alrab Al-Quran li-Da'as | 515 | arabic | Alrab Al-Quran li-Da'as | alrab-al-quran-li-da-as | https://qul.tarteel.ai/resources/tafsir/515 |
| 71 | Tafsir Al-Nasafi | 514 | arabic | Tafsir Al-Nasafi | tafsir-al-nasafi | https://qul.tarteel.ai/resources/tafsir/514 |
| 72 | Al-Muyassar fi Al-Gharib | 519 | arabic | Al-Muyassar fi Al-Gharib | al-muyassar-fi-al-gharib | https://qul.tarteel.ai/resources/tafsir/519 |
| 73 | Al Lubab fi Ulum Al Kitab | 516 | arabic | Al Lubab fi Ulum Al Kitab | al-lubab-fi-ulum-al-kitab | https://qul.tarteel.ai/resources/tafsir/516 |
| 74 | Jalal al-Din al-Mahalli and Jalal al-Din al-Suyuti | 523 | arabic | Tafsir Jalalayn | ar-tafsir-al-jalalayn | https://qul.tarteel.ai/resources/tafsir/523 |
| 75 | Tafsir Al-Baydawi | 518 | arabic | Tafsir Al-Baydawi | tafsir-al-baydawi | https://qul.tarteel.ai/resources/tafsir/518 |
| 76 | Al Jadwal fi I'rab Al Quran | 520 | arabic | Al Jadwal fi I'rab Al Quran | al-jadwal-fi-i-rab-al-quran | https://qul.tarteel.ai/resources/tafsir/520 |
| 77 | Tafsir Al-Razi | 488 | arabic | Tafsir Al-Razi | tafsir-al-razi | https://qul.tarteel.ai/resources/tafsir/488 |
| 78 | Tafsir Al Jalalayn - English | 573 | english | Tafsir Al Jalalayn - English | tafsir-al-jalalayn | https://qul.tarteel.ai/resources/tafsir/573 |
| 79 | Tafsir Ibn Juzay | 491 | arabic | Tafsir Ibn Juzay | tafsir-ibn-juzay | https://qul.tarteel.ai/resources/tafsir/491 |
| 80 | Tafsir As-Saadi - Persian | 485 | persian | Tafsir As-Saadi - Persian | fr-tafsir-as-saadi | https://qul.tarteel.ai/resources/tafsir/485 |
| 81 | Tafsir As-Saadi - Turkish | 484 | turkish | Tafsir As-Saadi - Turkish | turkish-tafsir-as-saadi-turkish | https://qul.tarteel.ai/resources/tafsir/484 |
| 82 | Mawsoo'at Al-Tafsir Al-Ma'thoor | 492 | arabic | Mawsoo'at Al-Tafsir Al-Ma'thoor | mawsoo-at-al-tafsir-al-ma-thoor | https://qul.tarteel.ai/resources/tafsir/492 |
| 83 | Tahlil Kalimat al-Qur'an | 487 | arabic | Tahlil Kalimat al-Qur'an | tahlil-kalimat-al-qur-an | https://qul.tarteel.ai/resources/tafsir/487 |
| 84 | Tafsir Ibn Uthaymeen | 486 | arabic | Tafsir Ibn Uthaymeen | tafsir-ibn-uthaymeen | https://qul.tarteel.ai/resources/tafsir/486 |
| 85 | Tafsir Makhi | 490 | arabic | Tafsir Makhi | tafsir-makhi | https://qul.tarteel.ai/resources/tafsir/490 |
| 86 | Thai Mokhtasar | 541 | thai | Thai Mokhtasar | thai-mokhtasar | https://qul.tarteel.ai/resources/tafsir/541 |
| 87 | Mahasin Al-Ta'wil Al-Qasimi | 524 | arabic | Mahasin Al-Ta'wil Al-Qasimi | mahasin-al-ta-wil-al-qasimi | https://qul.tarteel.ai/resources/tafsir/524 |
| 88 | Telugu Mokhtasar | 540 | telugu | Telugu Mokhtasar | telugu-mokhtasar | https://qul.tarteel.ai/resources/tafsir/540 |
| 89 | Uyghur Mokhtasar | 539 | uighur | Uyghur Mokhtasar | uyghur-mokhtasar | https://qul.tarteel.ai/resources/tafsir/539 |
| 90 | Pashto Mokhtasar | 533 | pashto | Pashto Mokhtasar | pashto-mokhtasar | https://qul.tarteel.ai/resources/tafsir/533 |
| 91 | Tafsir Al-Sam'ani | 529 | arabic | Tafsir Al-Sam'ani | tafsir-al-sam-ani | https://qul.tarteel.ai/resources/tafsir/529 |
| 92 | Azeri Mokhtasar | 537 | azeri | Azeri Mokhtasar | azeri-mokhtasar | https://qul.tarteel.ai/resources/tafsir/537 |
| 93 | Fulani Mokhtasar | 534 | fulah | Fulani Mokhtasar | fulani-mokhtasar | https://qul.tarteel.ai/resources/tafsir/534 |
| 94 | Al-Bahr Al-Muhit | 526 | arabic | Al-Bahr Al-Muhit | al-bahr-al-muhit | https://qul.tarteel.ai/resources/tafsir/526 |
| 95 | Tafsir Al-Tha'alibi | 528 | arabic | Tafsir Al-Tha'alibi | ar-tafsir-al-tha-alibi | https://qul.tarteel.ai/resources/tafsir/528 |
| 96 | Uzbek Mokhtasar | 538 | uzbek | Uzbek Mokhtasar | uzbek-mokhtasar | https://qul.tarteel.ai/resources/tafsir/538 |
| 97 | Tafsir Al-Tha'alibi | 527 | arabic | Tafsir Al-Tha'alibi | ar-tafsir-al-tha-alibi-527 | https://qul.tarteel.ai/resources/tafsir/527 |
| 98 | Adwa' Al-Bayan | 525 | arabic | Adwa' Al-Bayan | adwa-al-bayan | https://qul.tarteel.ai/resources/tafsir/525 |
| 99 | Ayah Dependency Graphs | 563 | arabic | Ayah Dependency Graphs | ayah-dependency-graphs | https://qul.tarteel.ai/resources/tafsir/563 |
| 100 | Serbian Mokhtasar | 543 | serbian | Serbian Mokhtasar | serbian-mokhtasar | https://qul.tarteel.ai/resources/tafsir/543 |
| 101 | Kurdish Mokhtasar | 542 | kurdish | Kurdish Mokhtasar | kurdish-mokhtasar | https://qul.tarteel.ai/resources/tafsir/542 |
| 102 | Al-Wajiz Wahidi | 489 | arabic | Al-Wajiz Wahidi | al-wajiz-wahidi | https://qul.tarteel.ai/resources/tafsir/489 |
| 103 | Tamil Mokhtasar | 554 | tamil | Tamil Mokhtasar | tamil-mokhtasar | https://qul.tarteel.ai/resources/tafsir/554 |
| 104 | Fath Al-Qadir Al-Shawkani | 494 | arabic | Fath Al-Qadir Al-Shawkani | fath-al-qadir-al-shawkani | https://qul.tarteel.ai/resources/tafsir/494 |
| 105 | Al Nashr li Ibn Al Jazari | 522 | arabic | Al Nashr li Ibn Al Jazari | al-nashr-li-ibn-al-jazari | https://qul.tarteel.ai/resources/tafsir/522 |
| 106 | Kyrgyz Mokhtasar | 536 | kyrgyz | Kyrgyz Mokhtasar | kyrgyz-mokhtasar | https://qul.tarteel.ai/resources/tafsir/536 |
| 107 | Al Qira'at Al Mawsoo'ah Al Qur'aniyyah | 521 | arabic | Al Qira'at Al Mawsoo'ah Al Qur'aniyyah | al-qira-at-al-mawsoo-ah-al-qur-aniyyah | https://qul.tarteel.ai/resources/tafsir/521 |
| 108 | Spanish Abridged Explanation of the Quran | 268 | spanish | Spanish Abridged Explanation of the Quran | spanish-mokhtasar | https://qul.tarteel.ai/resources/tafsir/268 |
| 109 | Tafsir Ibn Al-Jawzi | 496 | arabic | Tafsir Ibn Al-Jawzi | tafsir-ibn-al-jawzi | https://qul.tarteel.ai/resources/tafsir/496 |
| 110 | Tafsir Ibn Al-Qayyim | 500 | arabic | Tafsir Ibn Al-Qayyim | tafsir-ibn-al-qayyim | https://qul.tarteel.ai/resources/tafsir/500 |
| 111 | Hindi Mokhtasar | 535 | hindi | Hindi Mokhtasar | hindi-mokhtasar | https://qul.tarteel.ai/resources/tafsir/535 |
| 112 | Al-Durr Al-Manthur | 493 | arabic | Al-Durr Al-Manthur | al-durr-al-manthur | https://qul.tarteel.ai/resources/tafsir/493 |
| 113 | Jamia Al-Bayan AlIji | 508 | arabic | Jamia Al-Bayan AlIji | jamia-al-bayan-aliji | https://qul.tarteel.ai/resources/tafsir/508 |
| 114 | Tafsir Al-Samarqandi | 513 | arabic | Tafsir Al-Samarqandi | tafsir-al-samarqandi | https://qul.tarteel.ai/resources/tafsir/513 |
| 115 | Tafsir Ibn Abi Hatim | 502 | arabic | Tafsir Ibn Abi Hatim | tafsir-ibn-abi-hatim | https://qul.tarteel.ai/resources/tafsir/502 |
| 116 | Tafsir Al-Alusi | 501 | arabic | Tafsir Al-Alusi | tafsir-al-alusi | https://qul.tarteel.ai/resources/tafsir/501 |
| 117 | Al Dur Al Masun Lil Samin Al Halabi | 505 | arabic | Al Dur Al Masun Lil Samin Al Halabi | al-dur-al-masun-lil-samin-al-halabi | https://qul.tarteel.ai/resources/tafsir/505 |
| 118 | Tadabbur wa 'Amal | 517 | arabic | Tadabbur wa 'Amal | tadabbur-wa-amal | https://qul.tarteel.ai/resources/tafsir/517 |
| 119 | Fath Al-Bayan li Al-Qanuji | 495 | arabic | Fath Al-Bayan li Al-Qanuji | fath-al-bayan-li-al-qanuji | https://qul.tarteel.ai/resources/tafsir/495 |
| 120 | Tafsir Abi Al-Suaood | 497 | arabic | Tafsir Abi Al-Suaood | tafsir-abi-al-su-ood | https://qul.tarteel.ai/resources/tafsir/497 |
| 121 | Tafsir Al-Mawardi | 512 | arabic | Tafsir Al-Mawardi | tafsir-al-mawardi | https://qul.tarteel.ai/resources/tafsir/512 |
| 122 | Al-Kashshaf Al-Zamakhshari | 510 | arabic | Al-Kashshaf Al-Zamakhshari | al-kashshaf-al-zamakhshari | https://qul.tarteel.ai/resources/tafsir/510 |
| 123 | Dr. Ayman Fathih Al-Amer | 9001 | arabic | Tafsir Al-Jami' Al-Wajiz | ar-tafsir-al-jami-al-wajiz | https://github.com/yamanamr/quran-tafsir-jami-wajiz |

## Projects using this API

These public projects use the Tafsir API data. To add your project, [open an issue](https://github.com/spa5k/tafsir_api/issues) or a pull request.

### Apps and websites

| Project | Platform | Description |
| ------- | -------- | ----------- |
| [Al-Quran](https://play.google.com/store/apps/details?id=com.tariqmahmoodawan.alquran) | Android | Quran app with Urdu tafsir |
| [QuranWBW](https://quranwbw.com) ([source](https://github.com/marwan/quranwbw)) | Web | Read, listen to, and learn the Quran word by word |
| [Mihrab](https://mihrab.elghamri.se/) ([source](https://github.com/MihrabHQ/Mihrab)) | Mobile | Prayer times, Quran, duas and dhikr |
| [Khushu](https://github.com/greykaizen/khushu) | Android | Salah times, tasbeeh, Quran and hadith, private and free |
| [Ummah Library](https://ummahlibrary.org) ([source](https://github.com/UmmahLibrary/ummah-library)) | Web | Open-source Quran platform and Islamic knowledge library |
| [Learn the Quran](https://learn-the-quran.netlify.app/) ([source](https://github.com/Quran-Summer-of-Code/Learn-Quran-App)) | Mobile | Listen to, read and learn the Quran |
| [Tadabbur](https://tadabbur.fahrezi.fyi) ([source](https://github.com/fahreziadh/tadabbur)) | Web | Quran study: read, reflect and take notes |
| [Noor Connect](https://noor-connect.vercel.app) ([source](https://github.com/darkmaster0345/Noor-connect)) | Web | Privacy-focused Islamic app |
| [Quran Desktop](https://github.com/Obscyra/quran-desktop) | Windows, macOS | Madani Mushaf reader |
| [Quran Reader](https://ask-786.github.io/quran-reader/) ([source](https://github.com/ask-786/quran-reader)) | Windows, macOS, Linux | Offline Mushaf reader with tafsir and recitation |
| [MushafPlus](https://mon-coran-kappa.vercel.app) ([source](https://github.com/mohamedeyaf820/mon-coran)) | Web | Read, listen to and understand the Quran in Hafs and Warsh |
| [Hafiz](https://hafizquran.app) ([source](https://github.com/71iq/Hafiz)) | Mobile | Memorize the Quran through reflection |
| [Munib Tracker](https://munibtracker.app) ([source](https://github.com/mubbi/munib-tracker)) | Web | Track salah, dhikr and qadha |
| [IqraTime](https://iqratime.com/) ([source](https://github.com/UPASCO/IqraTime)) | Web | Quran reading and study |

### Libraries, APIs and tools

| Project | Description |
| ------- | ----------- |
| [islam.js](https://github.com/dev-ahmadbilal/islam.js) | TypeScript package with Quran text, tafsir and hadith ([npm](https://www.npmjs.com/package/islam.js)) |
| [Uloom Quran](https://github.com/h9-tec/uloom-quran) | Quranic sciences platform with comparative tafsir and semantic search |
| [DeenBridge AI](https://github.com/Deen-Bridge/dnb-ai) | Islamic knowledge assistant with verified Quran sources |
| [Bonyan API](https://api.bonyanoss.org) ([source](https://github.com/BonyanOSS/Bonyan-API)) | Quran and supplications API |
| [Aayah Info API](https://api.aayah.info) ([source](https://github.com/digitaldrreamer/aayah-info-api)) | Open-source API for Islamic content |
| [Quran MCP](https://github.com/Prince77-7/quranMCP) | MCP server for Quran, tafsir and hadith |
| [ScriptureBot](https://github.com/roman5x30/scripturebot) | Discord bot for quick access to Quran text and tafsir |

## Known data issues

Some upstream sources attach commentary to the wrong ayah. We do not write or reword tafsir text ourselves. When the correct text is in the same edition under a nearby ayah, we move it to the right ayah and list the move in [`data/text_moves.json`](data/text_moves.json). When another edition of the same book in this repository has the correct text, we copy it from there and list the ayahs in [`data/text_copies.json`](data/text_copies.json). When the correct text is not in the source, we leave the ayah empty and list it in that surah's `empty_ayahs.json` and in [`data/known_source_errors.json`](data/known_source_errors.json). We report each issue upstream.

| Edition | Ayahs left empty | Problem in the source | Upstream report |
| ------- | ---------------- | --------------------- | --------------- |
| `ur-tafsir-bayan-ul-quran`, `tafsir-bayan-ul-quran` | 43 ayahs: 13:1, 20:1, 21:1, 26:1–3, 28:1–2, 29:1, 30:1–2, 32:1–2, 61:1, 71:1–2, 72:1, 74:1, 81:1–3, 82:1–4, 86:1–3, 91:1, 93:1, 95:1–2, 96:1–3, 100:1, 101:1, 105:1, 106:1, 110:1–2, 111:1–2 | Grouped with the last ayah of the previous surah. The text is the commentary on that previous ayah. | [QUL #1055](https://github.com/TarteelAI/quranic-universal-library/issues/1055) |
| `en-tafsir-al-mukhtasar` | 2:3, 4:98, 14:49, 37:165, 42:49 | Grouped with the next ayah. The text explains only the next ayah. | [QUL #968](https://github.com/TarteelAI/quranic-universal-library/issues/968) |
| `serbian-mokhtasar` | 42:3 | The source has only one letter. | [#66](https://github.com/spa5k/tafsir_api/issues/66) |
| `ar-tafsir-al-baghawi` | 64:3 | The source has only the end of the commentary on 64:2. | [#66](https://github.com/spa5k/tafsir_api/issues/66) |
| `tafsir-ibn-uthaymeen` | 31:7–10 | The source has only a footnote number. | [#66](https://github.com/spa5k/tafsir_api/issues/66) |

Two slugs do not match their content. We keep them so that existing URLs continue to work:

- `fr-tafsir-as-saadi` is in Persian, not French.
- `ar-tafseer-tanwir-al-miqbas` is al-Tahrir wa al-Tanwir by Ibn Ashur, not Tanwir al-Miqbas.

If you find a problem in the data, please [open an issue](https://github.com/spa5k/tafsir_api/issues). Include the edition slug and the ayah.

## Text licenses

Some texts have their own terms. The MIT license of this repository does not replace these terms.

| Edition | Terms |
| ------- | ----- |
| `in-tafsir-jalalayn` | **Non-commercial use only.** The text is from [Tanzil](https://tanzil.net/trans/). For other uses, get permission from the translator or the publisher. |
| `ar-tafsir-al-jami-al-wajiz` | [CC BY-ND 4.0](https://creativecommons.org/licenses/by-nd/4.0/). Do not change the wording. |

## Contributing

We welcome contributions: more tafsirs, data fixes and new features. To add a tafsir, see [`internal/strategies/quran_strategy.go`](internal/strategies/quran_strategy.go) and the scripts below.

### Data generation

Most editions are generated from [QUL](https://qul.tarteel.ai/resources) SQLite exports:

1. `scripts/import_qul_sqlite.py` regenerates `tafsir/**` and `data/editions.json` from the downloaded databases.
2. `scripts/import_jami_wajiz.py` imports [Al-Jami' Al-Wajiz](https://github.com/yamanamr/quran-tafsir-jami-wajiz) (Dr. Ayman Fathih Al-Amer) from its JSON export. Clone the source into `tmp/jami-wajiz` first. The tafsir is licensed [CC BY-ND 4.0](https://creativecommons.org/licenses/by-nd/4.0/): the wording is redistributed unchanged.
3. `scripts/import_altafsir.py` imports English tafsirs from [altafsir.com](https://www.altafsir.com/) (for example Asbab Al-Nuzul by Al-Wahidi, id 86). It checks the title and copyright footer of every page, so text from another tafsir cannot get in.
4. `scripts/import_tanzil.py` imports translated tafsirs from [Tanzil](https://tanzil.net/trans/) (for example the Indonesian Al-Jalalayn, `id.jalalayn`). It checks that the file names the requested translation and has a text for every ayah. See [Text licenses](#text-licenses).
5. `scripts/check_tafsir_data.py` validates the generated tree (indexes match the per-ayah files, no empty or placeholder text, no stale `empty_ayahs` entries, and the ayahs in `data/known_source_errors.json` stay empty).

`data/text_moves.json` lists text that the source files under the wrong ayah. The QUL importer applies these moves, and `scripts/apply_text_moves.py` applies them to the existing tree. Both also apply `data/text_copies.json`, so a new import does not bring the errors back.

`data/known_source_errors.json` lists ayahs where the upstream text belongs to a different ayah. The importers leave these ayahs empty. See [Known data issues](#known-data-issues).

## Similar projects

- [Hadith API](https://github.com/fawazahmed0/hadith-api#readme)
- [Quran API](https://github.com/fawazahmed0/quran-api#readme)

## Notes

Some tafsirs, such as Fi Zilal al-Qur'an by Sayyid Qutb, were removed due to reports of problematic aqeedah by some users ([#25](https://github.com/spa5k/tafsir_api/issues/25)).

## Share

Please share this repo with others, and give it a ⭐ star on GitHub.

Thank you for being a part of our mission to spread the message of God to the world.
