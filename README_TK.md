# TMChat — Android (Capacitor) taslamasy

Bu taslama `www/index.html` faýlyny hakyky Android programma (AAB / APK) edip gaplaýar.
Android SDK gerek däl: ähli zady GitHub (mugt) özi ýasaýar.

## 1. Bir gezek: GitHub-a ýükle
1. github.com-da hasap aç, **New repository** → ady `tmchat-android`, **Private** saýla.
2. Şu papkadaky ähli faýllary repozitoriýa ýükle (**Add file → Upload files**).
   Gizlin `.github` papkasy görünmese: **Add file → Create new file**, ady `.github/workflows/android.yml`
   ýaz we faýlyň tekstini göçür. Edil şonuň ýaly `keystore.yml` üçin hem.
3. `capacitor.config.json` içindäki `appId` (`com.tmhub.tmchat`) — Play-a ýüklenenden soň **üýtgedip bolmaýar**.
   Başga at isleseň, ilkinji ýüklemeden öň üýtget.

## 2. Bir gezek: Play üçin açar (upload key) döret
1. **Actions → "Create upload key (run ONCE)" → Run workflow**.
2. Gutarandan soň artifact **TMChat-upload-key-PRIVATE** ýükle (zip). Içinde 3 faýl bar. `upload.jks` faýlyny ätiýaçlyk üçin sakla.
3. **Settings → Secrets and variables → Actions → New repository secret** bilen 4 sany gizlin ýazgy goş:
   | Ady | Bahasy |
   |---|---|
   | `KEYSTORE_BASE64` | `KEYSTORE_BASE64.txt` içindäki tutuş tekst |
   | `KEYSTORE_PASSWORD` | `secrets-values.txt` içindäki KEYSTORE_PASSWORD |
   | `KEY_PASSWORD` | `secrets-values.txt` içindäki KEY_PASSWORD |
   | `KEY_ALIAS` | `upload` |
4. Parollary hiç kime, şol sanda maňa hem ÝAZMA. Olar diňe GitHub Secrets-de durmaly.

## 3. Programmany ýasa
1. **Actions → "Build TMChat Android" → Run workflow** (wersiýa: `1.0.0`).
2. 10–15 minutdan artifact **TMChat-…** ýüklenýär. Içinde:
   - `TMChat-test.apk`: telefonyňa guraşdyryp synap görmek üçin;
   - `TMChat-release.aab`: Google Play-a ýüklemek üçin (şol bir açar bilen gol çekilen).
3. Täze wersiýa: `www/index.html` faýlyny täzesi bilen çalyş, workflow-y ýene işlet. `versionCode` özbaşdak artýar.

## 4. Telefonda barlamaly zatlar (ilkinji synag)
- Gmail bilen giriş, hasap geçişi.
- Zwonok: kamera we mikrofon rugsady soralýarmy, ses/wideo gidýärmi.
- Klawiatura çatda ýapylanda/açylanda giriş meýdany dogry ýerde durýarmy.
- Yza (back) düwmesi: bölümlerden yza gaýdýarmy, esasy ekranda programmadan çykýarmy.
- Ýokarky status bar we aşaky nawigasiýa bilen goşulyşmak (header ýapylmaýarmy).
- Surat/faýl ýüklemek we galereýa.
Näsazlyk tapsaň, ekran suratyny maňa iber, düzederin.

## 5. Google Play
1. play.google.com/console — developer hasap (bir gezeklik töleg bar, bahasyny Console-da gör). Shahsy hasap bolsa:
   **iň az 12 test ulanyjy, yzly-yzyna 14 gün ýapyk test (Closed testing)** zerur, soň production.
2. **Create app** → AAB-y **Closed testing**-e ýükle. Play App Signing-i **açyk** goý.
3. Dükan sahypasy: ikon üçin `assets/play-store-icon-512.png`, ekran suratlary, gysga/uzyn düşündiriş.
4. Hökman: **Privacy policy URL**, **Data safety** formasy, **Content rating**, **Account deletion** (programmada bar),
   ulanyjy mazmuny üçin şikaýat/blok funksiýalary.
5. ⚠ **Töleg:** Gold/Premium satyn almak Play-yň sanly harytlar syýasaty bilen gabat gelmezligi mümkin (Play Billing talap edilýär).
   Production-a çykarmazdan öň Play Console-daky "Payments" syýasatyny gör.

## Entek ýok (indiki tapgyr)
- Programma ýapykka push bildirişler we gelýän zwonogyň uly ekrany (Firebase + serwer funksiýasy gerek).
- Faýl/surat "Save" (göni ýüklemek) käbir ýagdaýda goşmaça plugin talap edip biler.
