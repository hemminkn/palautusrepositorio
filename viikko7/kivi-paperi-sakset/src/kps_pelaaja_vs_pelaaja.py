from tuomari import Tuomari


class KPSPelaajaVsPelaaja:
    def pelaa(self):
        tuomari = Tuomari()

        ekan_siirto = input("Ensimmäisen pelaajan siirto: ")
        tokan_siirto = input("Toisen pelaajan siirto: ")

        while (
            self._onko_ok_siirto(ekan_siirto)
            and self._onko_ok_siirto(tokan_siirto)
            and tuomari.voittaja() is None
        ):
            tuomari.kirjaa_siirto(ekan_siirto, tokan_siirto)
            print(tuomari)

            if tuomari.voittaja() is not None:
                break

            ekan_siirto = input("Ensimmäisen pelaajan siirto: ")
            tokan_siirto = input("Toisen pelaajan siirto: ")

        print("Kiitos!")
        print(tuomari)
        if tuomari.voittaja() == 1:
            print("Ensimmäinen pelaaja voitti ottelun!")
        elif tuomari.voittaja() == 2:
            print("Toinen pelaaja voitti ottelun!")

    def _onko_ok_siirto(self, siirto):
        return siirto == "k" or siirto == "p" or siirto == "s"
