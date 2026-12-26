# Spotify şarkı popülerliği · Final

Sanatçı adı modele verilmeden ses özellikleri popülerliği ne kadar açıklayabilir?
[Colab'da aç](https://colab.research.google.com/github/Kamoment/spotify-sarki-populerlik-analizi/blob/main/notebooks/Final.ipynb) · [Kaynak veri](https://www.kaggle.com/datasets/maharshipandya/-spotify-tracks-dataset) · [Vize ve 6. hafta](docs/vize-ve-hafta6.md)

## Deney
Maharshi Pandya'nın Spotify Tracks Dataset arşivinde 114000 satırdan 89740 benzersiz, geçerli kayıt kaldı.
Aynı artists metni iki kümeye düşmez. Ortak sanatçıların farklı künyelerde görünmesi mümkündür.
Eğitim 72065, test 17675 kayıt. Tohum 42. StandardScaler yalnızca doğrusal modelin eğitim kümesinde öğrenilir.
Orman 80 ağaç ve yaprak başına en az 5 gözlem kullanır. Amaç kayıtlı puanı kestirmektir. Bu çalışma gelecekteki dinlenmeyi veya nedenselliği ölçmez.

| Model | MAE | RMSE | R² |
|---|---:|---:|---:|
| Ortalama | 17.4929 | 20.8246 | -0.0003 |
| Doğrusal regresyon | 16.9168 | 20.5005 | 0.0306 |
| Rastgele orman | 15.8697 | 19.9992 | 0.0774 |

![Hata karşılaştırması](outputs/final/mae.png)

## Çalıştırma
Python 3.12 ile depo kökünde boş bir sanal ortam açın. Windows PowerShell için:

    python -m venv .venv
    .venv/Scripts/python.exe -m pip install -r requirements.txt
    .venv/Scripts/python.exe -m pytest -v
    .venv/Scripts/python.exe analysis.py

Linux ve macOS için .venv/Scripts/python.exe yerine .venv/bin/python kullanın.
NumPy, SciPy ve pandas sayısal işlemler ve veri hazırlama, scikit-learn modelleme, Matplotlib grafik, PyTest doğrulama için kullanılır.
İlk çalıştırmada internet gerekir. Kaggle isteği engellenirse dataset.csv içeren orijinal ZIP dosyasını data/tracks.zip olarak kaydedin.
Kullanılan arşivin SHA-256 değeri be5216c0c811283c5db3e3af83cffa59873cc5fa375222f3280782776e289176.
Eski 10 şarkılık örnek finalde kullanılmaz. outputs/final içinde results.json, mae.png ve yerelde üretilen predictions.csv bulunur.
[Yedi senaryonun kaydı](outputs/final/pytest.txt) sentetik test girdilerine dayanır. Tam analiz ayrıca gerçek veriyle çalıştırılmıştır.

## Tasarım
![Kullanım](use_case_diagram.png)
![Sınıflar](class_diagram.png)
![Etkinlik](activity_diagram.png)

Kod, test, diyagram ve metinlerin hazırlanmasında üretken yapay zekâ kullanılmıştır.
