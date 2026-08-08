from django.db import models

# Create your models here.
class Filial(models.Model):
    nomi = models.CharField(max_length=100)
    manzil = models.TextField(null=True, blank=True)
    telefon = models.CharField(max_length=20, null=True, blank=True)

    def __str__(self):
        return self.nomi


class Xona(models.Model):
    nomi = models.CharField(max_length=100)
    filial = models.ForeignKey("Filial", on_delete=models.CASCADE, related_name='xonalar')

    def __str__(self):
        return f"{self.nomi} ({self.filial.nomi})"


class Kurs(models.Model):
    nomi = models.CharField(max_length=100)
    dars_davomiyligi = models.DurationField()  # Masalan: 01:30:00 (1 soat 30 minut)
    davomiyligi_oy = models.PositiveIntegerField()  # Kurs necha oy davom etadi
    narxi = models.DecimalField(max_digits=10, decimal_places=2)  # Masalan: 180000.00
    izoh = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.nomi}"


class Xodim(models.Model):
    JINS = [
        ('erkak', 'Erkak'),
        ('ayol', 'Ayol'),
    ]

    ROL = [
        ('oqituvchi', 'O‘qituvchi'),
        ('admin', 'Administrator'),
        ('direktor', 'Direktor'),
        ('stajyor', 'Stajyor'),
        ('boshqa', 'Boshqa'),
    ]

    ism_fam = models.CharField(max_length=100)
    telefon = models.CharField(max_length=20)
    tugilgan_sana = models.DateField()
    jinsi = models.CharField(max_length=5, choices=JINS)
    rasm = models.ImageField(upload_to='xodimlar/', null=True, blank=True)
    parol = models.CharField(max_length=128, null=True, blank=True)
    filial = models.ManyToManyField(Filial)
    rol = models.CharField(max_length=20, choices=ROL)

    def __str__(self):
        return f"{self.ism_fam} ({self.get_rol_display()})"


class Talaba(models.Model):
    JINS_CHOICES = [
        ('erkak', 'Erkak'),
        ('ayol', 'Ayol'),
    ]

    STATUS_CHOICES = [
        ('lead', 'Lid'),
        ('student', 'Talaba'),
        ('test', 'Sinov'),
        ('out', 'Chiqib ketgan'),
        ('inactive', 'Faol emas'),
    ]

    ism_fam = models.CharField(max_length=100)
    telefon = models.CharField(max_length=20)
    tugilgan_sana = models.DateField()
    jinsi = models.CharField(max_length=5, choices=JINS_CHOICES)
    izoh = models.TextField(blank=True, null=True)
    qoshimcha_aloqa = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    telegram = models.CharField(max_length=100, blank=True, null=True)
    manzil = models.TextField(blank=True, null=True)
    parol = models.CharField(max_length=128, null=True, blank=True)
    filial = models.ForeignKey("Filial", on_delete=models.CASCADE, related_name='talabalar')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='lead')
    yaratilgan_vaqt = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.ism_fam


class OtaOna(models.Model):
    ism_fam = models.CharField(max_length=100)
    telefon1 = models.CharField(max_length=20)
    telefon2 = models.CharField(max_length=20, blank=True, null=True)
    rol = models.CharField(max_length=10, choices=[('ota', 'Ota'), ('ona', 'Ona')])
    talaba = models.ForeignKey(Talaba, on_delete=models.CASCADE, related_name='ota_ona')

    class Meta:
        unique_together = ['talaba', 'rol']

    def __str__(self):
        return f"{self.rol.capitalize()} - {self.ism_fam}"


class Guruh(models.Model):
    KUNLAR_CHOICES = [
        ('toq', 'Toq kunlar'),
        ('juft', 'Juft kunlar'),
        ('har_kuni', 'Har kuni'),
    ]

    nomi = models.CharField(max_length=100)
    kurs = models.ForeignKey("Kurs", on_delete=models.CASCADE, related_name='guruhlar')
    oqituvchi = models.ForeignKey("Xodim", on_delete=models.SET_NULL, null=True, related_name='guruhlar')
    xona = models.ForeignKey("Xona", on_delete=models.SET_NULL, null=True, related_name='guruhlar')
    kunlar = models.CharField(max_length=20, choices=KUNLAR_CHOICES)
    dars_boshlanish_vaqti = models.TimeField()
    dars_tugash_vaqti = models.TimeField(blank=True, null=True)
    boshlanish_sana = models.DateField()
    filial = models.ForeignKey("Filial", on_delete=models.CASCADE, related_name='guruhlar')

    class Meta:
        unique_together = ['xona', 'kunlar', 'dars_boshlanish_vaqti']

    def __str__(self):
        return self.nomi


class TalabaGuruh(models.Model):
    STATUS_CHOICES = [
        ('sinov', 'Sinov'),
        ('aktiv', 'Aktiv'),
        ('chiqdi', 'Chiqib ketgan'),
        ('tugadi', 'Tugatdi'),
    ]

    talaba = models.ForeignKey("Talaba", on_delete=models.CASCADE, related_name='guruhlari')
    guruh = models.ForeignKey("Guruh", on_delete=models.CASCADE, related_name='talabalari')
    boshlanish_sanasi = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='sinov')
    balans = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    chegirma = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, default=0.00)
    izoh = models.TextField(blank=True, null=True)
    yaratilgan_vaqt = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['talaba', 'guruh']  # Bir talaba bir guruhga faqat bir marta

    def __str__(self):
        return f"{self.talaba.ism_fam} → {self.guruh.nomi}"


class Davomat(models.Model):
    HOLAT_CHOICES = [
        ('bor', 'Bor'),
        ('yoq', 'Yo‘q'),
        ('kech_qoldi', 'Kech qoldi'),
        ('ogohlantirish', 'Ogohlantirish'),
    ]

    talaba = models.ForeignKey("Talaba", on_delete=models.CASCADE, related_name='davomatlar')
    guruh = models.ForeignKey("Guruh", on_delete=models.CASCADE, related_name='davomatlar')
    sana = models.DateField()
    holat = models.CharField(max_length=20, choices=HOLAT_CHOICES)
    yaratilgan_vaqt = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['talaba', 'sana']  # Bir kunga bitta yo‘qlama bo‘lishi shart

    def __str__(self):
        return f"{self.talaba.ism_fam} - {self.sana} - {self.holat}"


class Tolov(models.Model):
    TOLOV_TURLARI = [
        ('naqd', 'Naqd'),
        ('click', 'Click'),
        ('karta', 'Karta'),
        ('bank', 'Bank'),
    ]

    talaba = models.ForeignKey("TalabaGuruh", on_delete=models.CASCADE, related_name='tolovlar')
    sana = models.DateField()
    miqdor = models.DecimalField(max_digits=10, decimal_places=2)
    tolov_turi = models.CharField(max_length=10, choices=TOLOV_TURLARI)
    izoh = models.TextField(blank=True, null=True)
    xodim = models.ForeignKey("Xodim", on_delete=models.SET_NULL, null=True, blank=True, related_name='tolovlar')
    yaratilgan_vaqt = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.talaba.ism_fam} - {self.miqdor} so‘m - {self.sana}"


class Material(models.Model):
    sarlavha = models.CharField(max_length=200)
    fayl = models.FileField(upload_to='materiallar/')
    tavsif = models.TextField(blank=True, null=True)
    guruh = models.ForeignKey("Guruh", on_delete=models.CASCADE, related_name='materiallar')
    yuklovchi = models.ForeignKey("Xodim", on_delete=models.SET_NULL, null=True)
    yaratilgan_vaqt = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.sarlavha


class Test(models.Model):
    nomi = models.CharField(max_length=200)
    fayl = models.FileField(upload_to='testlar/')
    guruh = models.ForeignKey("Guruh", on_delete=models.CASCADE, related_name='testlar')
    yuklovchi = models.ForeignKey("Xodim", on_delete=models.SET_NULL, null=True)
    yaratilgan_vaqt = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nomi


class IshHaqqiHisobi(models.Model):
    oqituvchi = models.ForeignKey("Xodim", on_delete=models.CASCADE)
    guruh = models.ForeignKey("Guruh", on_delete=models.CASCADE)
    sanadan = models.DateField()
    sanagacha = models.DateField()
    dars_soni = models.IntegerField(default=0)
    talaba_soni = models.IntegerField(default=0)
    foiz = models.DecimalField(max_digits=5, decimal_places=2)
    umumiy_haqi = models.DecimalField(max_digits=10, decimal_places=2)
    yaratilgan_vaqt = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.oqituvchi.ism_fam} - {self.umumiy_haqi} so‘m"





class Qarz(models.Model):
    xodim = models.ForeignKey("Xodim", on_delete=models.CASCADE)
    sanasi = models.DateField()
    summa = models.DecimalField(max_digits=12, decimal_places=2)
    sabab = models.CharField(max_length=255)
    qaytardi_mi = models.BooleanField(default=False)
    qaytarilgan_sana = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.xodim.ism} - {self.summa} so‘m"

class XarajatTurkum(models.Model):
    name = models.CharField(max_length=20)
    izoh = models.TextField()
    image = models.ImageField(upload_to='xarajat/')
    umumiy_narx = models.DecimalField(max_digits=20, decimal_places=2, blank=True,default=0.00)

    def __str__(self):
        return self.name

class Xarajat(models.Model):
    nomi = models.CharField(max_length=200)
    sanasi = models.DateField()
    turkum = models.ForeignKey(XarajatTurkum,on_delete=models.CASCADE )
    oluvchi = models.ForeignKey(Xodim, models.CASCADE)  # yoki ForeignKey("Xodim")
    summa = models.DecimalField(max_digits=12, decimal_places=2)
    izoh = models.TextField(blank=True, null=True)


    def __str__(self):
        return f"{self.nomi} — {self.summa} so‘m"
