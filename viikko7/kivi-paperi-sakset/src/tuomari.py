
# Luokka pitää kirjaa ensimmäisen ja toisen pelaajan pisteistä sekä tasapelien määrästä.
class Tuomari:
    VOITTOON_TARVITTAVAT_PISTEET = 3

    def __init__(self):
        self.ekan_pisteet = 0
        self.tokan_pisteet = 0
        self.tasapelit = 0
        self.eka_johto = 0
        self.toka_johto = 0

    def voittaja(self):
        if self.ekan_pisteet >= self.VOITTOON_TARVITTAVAT_PISTEET:
            if self.eka_johto >= 2:
                return 1
        if self.tokan_pisteet >= self.VOITTOON_TARVITTAVAT_PISTEET:
            if self.toka_johto >= 2:
                return 2
        return None

    def kirjaa_siirto(self, ekan_siirto, tokan_siirto):
        if self._tasapeli(ekan_siirto, tokan_siirto):
            self.tasapelit = self.tasapelit + 1
            self._johto(0)
        elif self._eka_voittaa(ekan_siirto, tokan_siirto):
            self.ekan_pisteet = self.ekan_pisteet + 1
            self._johto(1)
        else:
            self.tokan_pisteet = self.tokan_pisteet + 1
            self._johto(2)

    def __str__(self):
        return f"Pelitilanne: {self.ekan_pisteet} - {self.tokan_pisteet}\nTasapelit: {self.tasapelit}"

    # sisäinen metodi, jolla tarkistetaan johto:
    def _johto(self, kumpi):
        if kumpi == 1:
            self.eka_johto += 1
            self.toka_johto = 0
        elif kumpi == 2:
            self.toka_johto += 1
            self.eka_johto = 0
        else:
            self.toka_johto = 0
            self.eka_johto = 0

    # sisäinen metodi, jolla tarkastetaan tuliko tasapeli
    def _tasapeli(self, eka, toka):
        if eka == toka:
            return True

        return False

    # sisäinen metodi joka tarkastaa voittaako eka pelaaja tokan
    def _eka_voittaa(self, eka, toka):
        if eka == "k" and toka == "s":
            return True
        elif eka == "s" and toka == "p":
            return True
        elif eka == "p" and toka == "k":
            return True

        return False
