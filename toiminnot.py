"""Pelaajat, chat ja hallinta -toiminnot sekä ikkunan mukautuva asettelu.

Komennot: https://pp2.propilkki.net/komennot/
"""
import tkinter as tk
from tkinter import messagebox, ttk

from kieli import t
from ui import (F, HIMMEA_VARI, Kortti, Nappi, PINTA, PINTA2, PRIMARY, REUNA2, TEKSTI, TUMMA,
                otsikko, pieni_otsikko)

SARAKE = 372           # keskimmäisen ja oikean sarakkeen leveys
KOLME_ALKAEN = 1180    # rungon leveys, josta alkaen kolme saraketta vierekkäin
KAKSI_ALKAEN = 820
VALILEHDET = ('kisa', 'pelaajat', 'hallinta')


def yksi_rivi(teksti):
    return ' '.join(str(teksti).split())


class Toiminnot:
    """Sekoiteluokka App-luokalle."""

    def _toimintojen_tila(self):
        self.valilehti = 'kisa'
        self.viesti = tk.StringVar()
        self.viesti_admineille = tk.BooleanVar(value=False)
        self.yksityisviesti = tk.StringVar()
        self.potku_min = tk.StringVar(value='5')
        self.botti_taso = tk.StringVar(value='2')
        self.botti_nimi = tk.StringVar()
        self.botti_joukkue = tk.StringVar()
        self.botti_id = tk.StringVar()
        self.pelaajamaara = tk.StringVar()
        self.tervehdys = tk.StringVar()
        self.admin_tervehdys = tk.StringVar()
        self.tauko_min = tk.StringVar(value='5')
        self.tauko_teksti = tk.StringVar()
        self.odotus_s = tk.StringVar()
        self.pelisalasana = tk.StringVar()
        self._pelaajat = []          # [(numero tai None, nimi, odottaa)]

    # ------------------------------------------------------------ mukautuva runko
    def _rakenna_runko(self, bg):
        kehys = tk.Frame(self, bg=bg)
        kehys.pack(fill='both', expand=True)
        self.sivu = tk.Canvas(kehys, bg=bg, highlightthickness=0)
        self.sivu_vieritys = ttk.Scrollbar(kehys, orient='vertical', command=self.sivu.yview)
        self.sivu.configure(yscrollcommand=self.sivu_vieritys.set)
        self.sivu.pack(side='left', fill='both', expand=True)
        runko = tk.Frame(self.sivu, bg=bg)
        self._runko_id = self.sivu.create_window(0, 0, window=runko, anchor='nw')
        vasen, oikea, sk = (tk.Frame(runko, bg=bg) for _ in range(3))
        for f in (oikea, sk):
            tk.Frame(f, bg=bg, width=SARAKE, height=0).pack()
        self._sarakkeet_f = (runko, vasen, oikea, sk)
        self._asettelu_tila = None
        self._vieritys_nakyy = False
        self.sivu.bind('<Configure>', lambda e: self._asettele())
        return vasen, oikea, sk

    def _asettele(self):
        """1-3 saraketta leveyden mukaan; jos ei mahdu korkeuteen, sivu vierittyy."""
        if not self.sivu.winfo_exists():
            return
        w, h = self.sivu.winfo_width(), self.sivu.winfo_height()
        if w < 50 or h < 50:
            return
        runko, vasen, oikea, sk = self._sarakkeet_f
        tila = 3 if w >= KOLME_ALKAEN else 2 if w >= KAKSI_ALKAEN else 1
        if tila != self._asettelu_tila:
            self._asettelu_tila = tila
            for f in (vasen, oikea, sk):
                f.grid_forget()
            for i in range(3):
                runko.columnconfigure(i, weight=0, minsize=0)
                runko.rowconfigure(i, weight=0, minsize=0)
            if tila == 3:
                vasen.grid(row=0, column=0, sticky='nsew', padx=(16, 0), pady=14)
                oikea.grid(row=0, column=1, sticky='nsew', padx=(12, 0), pady=14)
                sk.grid(row=0, column=2, sticky='nsew', padx=(12, 16), pady=14)
                runko.columnconfigure(0, weight=1)
                runko.rowconfigure(0, weight=1)
            elif tila == 2:
                vasen.grid(row=0, column=0, rowspan=2, sticky='nsew', padx=(16, 0), pady=14)
                oikea.grid(row=0, column=1, sticky='nsew', padx=(12, 16), pady=(14, 10))
                sk.grid(row=1, column=1, sticky='nsew', padx=(12, 16), pady=(0, 14))
                runko.columnconfigure(0, weight=1)
                runko.rowconfigure(1, weight=1)
            else:
                oikea.grid(row=0, column=0, sticky='nsew', padx=16, pady=(14, 10))
                sk.grid(row=1, column=0, sticky='nsew', padx=16, pady=(0, 10))
                vasen.grid(row=2, column=0, sticky='nsew', padx=16, pady=(0, 14))
                runko.columnconfigure(0, weight=1)
        runko.update_idletasks()
        korkeus = max(runko.winfo_reqheight(), h)
        self.sivu.itemconfigure(self._runko_id, width=w, height=korkeus)
        self.sivu.configure(scrollregion=(0, 0, w, korkeus))
        tarvitaan = korkeus > h
        if tarvitaan != self._vieritys_nakyy:
            self._vieritys_nakyy = tarvitaan
            if tarvitaan:
                self.sivu_vieritys.pack(side='right', fill='y')
            else:
                self.sivu_vieritys.pack_forget()
                self.sivu.yview_moveto(0)

    def _rulla(self, e):
        """Rulla vierittää vain listoja ja sivua, ei koskaan vaihda asetuksia."""
        askel = -1 * (e.delta // 120)
        w = e.widget
        if not isinstance(w, tk.Misc):
            return 'break'
        if w.winfo_toplevel() is not self:
            if isinstance(w, tk.Text):
                w.yview_scroll(askel, 'units')
        elif w is self.loki or w is self.pelaajalista:
            w.yview_scroll(askel, 'units')
        elif self._vieritys_nakyy and not str(w).startswith(str(self.canvas)):
            self.sivu.yview_scroll(askel * 3, 'units')
        else:
            self.canvas.yview_scroll(askel, 'units')
        return 'break'

    # ------------------------------------------------------------ apuosat
    def _rivi(self, s, pady=(0, 6)):
        r = tk.Frame(s, bg=PINTA)
        r.pack(fill='x', pady=pady)
        return r

    def _napit(self, s, napit, pady=(0, 6), korkeus=34):
        """Tasaleveä nappirivi: [(teksti, komento, variantti?)]."""
        r = self._rivi(s, pady)
        for i, (teksti, komento, *v) in enumerate(napit):
            r.columnconfigure(i, weight=1, uniform='n')
            Nappi(r, teksti, komento, v[0] if v else 'secondary', korkeus, koko=9).grid(
                row=0, column=i, sticky='ew', padx=(0 if i == 0 else 6, 0))
        return r

    def _kentta_ja_nappi(self, s, muuttuja, teksti, komento, pady=(0, 6)):
        r = self._rivi(s, pady)
        Nappi(r, teksti, komento, 'secondary', 34, 110, 9).pack(side='right', padx=(8, 0))
        e = ttk.Entry(r, textvariable=muuttuja, width=8)
        e.pack(side='left', fill='x', expand=True)
        e.bind('<Return>', lambda _: komento())
        return e

    def _kortti(self, vanhempi, nimi):
        k = Kortti(vanhempi)
        k.pack(fill='x', pady=(0, 10))
        otsikko(k.sisa, nimi).pack(fill='x', pady=(0, 6))
        return k.sisa

    def _komento(self, komento, nayta=None):
        self.laheta([yksi_rivi(komento)], nayta=[yksi_rivi(nayta)] if nayta else None)

    def _numero(self, muuttuja, alin, ylin):
        a = muuttuja.get().strip()
        if a.isdigit() and alin <= int(a) <= ylin:
            return int(a)
        self.status.set(t('anna_luku', a=alin, b=ylin))
        return None

    # ------------------------------------------------------------ välilehdet
    def _rakenna_valilehdet(self, oikea):
        r = tk.Frame(oikea, bg=self['bg'])
        r.pack(fill='x', pady=(0, 10))
        self.valilehti_napit = {}
        for i, avain in enumerate(VALILEHDET):
            r.columnconfigure(i, weight=1, uniform='v')
            n = Nappi(r, t('vl_' + avain), lambda a=avain: self.nayta_valilehti(a), 'secondary', 32,
                      bg=self['bg'])
            n.grid(row=0, column=i, sticky='ew', padx=(0 if i == 0 else 6, 0))
            self.valilehti_napit[avain] = n
        self.sivut = {a: tk.Frame(oikea, bg=self['bg']) for a in VALILEHDET}
        self._sivu_pelaajat(self.sivut['pelaajat'])
        self._sivu_hallinta(self.sivut['hallinta'])
        return self.sivut['kisa']

    def nayta_valilehti(self, avain):
        self.valilehti = avain
        for a, f in self.sivut.items():
            f.pack_forget()
            self.valilehti_napit[a].aseta_variantti('primary' if a == avain else 'secondary')
        self.sivut[avain].pack(fill='x')
        self.after(100, self._asettele)

    def _sivu_pelaajat(self, sivu):
        s = self._kortti(sivu, t('vl_pelaajat'))
        r = self._rivi(s)
        self.pelaajalista = tk.Listbox(
            r, height=9, activestyle='none', exportselection=False, bg='#070d13', fg=TEKSTI,
            selectbackground=PRIMARY, selectforeground=TUMMA, relief='flat', font=F(10),
            highlightthickness=1, highlightbackground=REUNA2, highlightcolor=REUNA2)
        sb = ttk.Scrollbar(r, orient='vertical', command=self.pelaajalista.yview)
        self.pelaajalista.configure(yscrollcommand=sb.set)
        sb.pack(side='right', fill='y')
        self.pelaajalista.pack(side='left', fill='both', expand=True)
        pieni_otsikko(s, t('yksityisviesti')).pack(fill='x')
        self._kentta_ja_nappi(s, self.yksityisviesti, t('laheta_viesti'), self.laheta_yksityis)
        self._napit(s, [(t('mykista'), lambda: self.pelaajalle('/mute')),
                        (t('poista_mykistys'), lambda: self.pelaajalle('/unmute'))])
        self._napit(s, [(t('peliin'), lambda: self.pelaajalle('/in')),
                        (t('pois_pelista'), lambda: self.pelaajalle('/out'))])
        pieni_otsikko(s, t('potku_minuutit')).pack(fill='x')
        r = self._rivi(s)
        Nappi(r, t('potkaise'), self.potkaise, 'danger', 34, 150, 9).pack(side='right', padx=(8, 0))
        ttk.Entry(r, textvariable=self.potku_min, width=6).pack(side='left', fill='x', expand=True)
        self._napit(s, [('/names', lambda: self._komento('/names')),
                        ('/admins', lambda: self._komento('/admins')),
                        ('/atstart', lambda: self._komento('/atstart')),
                        ('/unban', lambda: self._komento('/unban'))], pady=(0, 0))

        s = self._kortti(sivu, t('botit'))
        pieni_otsikko(s, t('botti_kentat')).pack(fill='x')
        r = self._rivi(s)
        ttk.Combobox(r, textvariable=self.botti_taso, values=['1', '2', '3'], state='readonly',
                     width=3).pack(side='left')
        ttk.Entry(r, textvariable=self.botti_nimi, width=10).pack(side='left', fill='x',
                                                                 expand=True, padx=6)
        ttk.Entry(r, textvariable=self.botti_joukkue, width=8).pack(side='left')
        self._napit(s, [(t('lisaa_botti'), self.lisaa_botti),
                        (t('listaa_botit'), lambda: self._komento('/bots'))])
        pieni_otsikko(s, t('botin_id')).pack(fill='x')
        r = self._rivi(s)
        Nappi(r, t('vaihda_joukkue'), self.botin_joukkue, 'secondary', 34, 130, 9).pack(
            side='right', padx=(8, 0))
        Nappi(r, t('poista_botti'), self.poista_botti, 'secondary', 34, 110, 9).pack(
            side='right', padx=(8, 0))
        ttk.Entry(r, textvariable=self.botti_id, width=4).pack(side='left', fill='x', expand=True)
        self._napit(s, [(t('autobotit') + ' ON', lambda: self._komento('/autobots on')),
                        (t('autobotit') + ' OFF', lambda: self._komento('/autobots off'))],
                    pady=(0, 0))

    def _sivu_hallinta(self, sivu):
        s = self._kortti(sivu, t('chat_ja_naytto'))
        pieni_otsikko(s, t('julkinen_chat')).pack(fill='x')
        self._napit(s, [('ON', lambda: self._komento('/chat on')),
                        ('OFF', lambda: self._komento('/chat off')),
                        (t('chat_reg'), lambda: self._komento('/chat reg'))])
        for verbi, nimi in (('show', t('nayta_jaalla')), ('hide', t('piilota_jaalla'))):
            pieni_otsikko(s, nimi).pack(fill='x')
            self._napit(s, [(t('nimet'), lambda v=verbi: self._komento(f'/{v} names')),
                            (t('joukkueet'), lambda v=verbi: self._komento(f'/{v} teams')),
                            (t('kaikki'), lambda v=verbi: self._komento(f'/{v} all'))])

        s = self._kortti(sivu, t('viestit_ja_ajastin'))
        pieni_otsikko(s, t('tervehdys')).pack(fill='x')
        self._kentta_ja_nappi(s, self.tervehdys, t('aseta'),
                              lambda: self.tekstikomento('/hello', self.tervehdys))
        pieni_otsikko(s, t('admin_tervehdys')).pack(fill='x')
        self._kentta_ja_nappi(s, self.admin_tervehdys, t('aseta'),
                              lambda: self.tekstikomento('/adminhello', self.admin_tervehdys))
        pieni_otsikko(s, t('taukoajastin')).pack(fill='x')
        r = self._rivi(s, (0, 0))
        Nappi(r, t('aseta'), self.aseta_tauko, 'secondary', 34, 110, 9).pack(side='right', padx=(8, 0))
        ttk.Entry(r, textvariable=self.tauko_min, width=4).pack(side='left')
        ttk.Entry(r, textvariable=self.tauko_teksti, width=8).pack(side='left', fill='x',
                                                                  expand=True, padx=(6, 0))

        s = self._kortti(sivu, t('hostin_asetukset'))
        pieni_otsikko(s, t('pelaajamaara')).pack(fill='x')
        self._kentta_ja_nappi(s, self.pelaajamaara, t('aseta'), self.aseta_pelaajamaara)
        pieni_otsikko(s, t('odotusaika')).pack(fill='x')
        self._kentta_ja_nappi(s, self.odotus_s, t('aseta'), self.aseta_odotus)
        pieni_otsikko(s, t('pelisalasana')).pack(fill='x')
        self._kentta_ja_nappi(s, self.pelisalasana, t('aseta'), self.aseta_pelisalasana).configure(
            show='•')
        self._napit(s, [(t('poista_salasana'), lambda: self._komento('/password off')),
                        ('Autoban ON', lambda: self._komento('/autoban on')),
                        ('Autoban OFF', lambda: self._komento('/autoban off'))], pady=(0, 4))
        tk.Label(s, text=t('vain_hostille'), bg=PINTA, fg=HIMMEA_VARI, font=F(9), anchor='w',
                 justify='left', wraplength=SARAKE - 40).pack(fill='x')

    # ------------------------------------------------------------ chat
    def _rakenna_viestikentta(self, s):
        """Viestikenttä lokin alle. Kauttaviivalla alkava teksti on komento."""
        r = tk.Frame(s, bg=PINTA)
        r.pack(side='bottom', fill='x', pady=(8, 0))
        ttk.Checkbutton(r, text=t('vain_admineille'), variable=self.viesti_admineille).pack(
            side='bottom', anchor='w', pady=(4, 0))
        Nappi(r, t('laheta_viesti'), self.laheta_viesti, 'primary', 34, 90, 9).pack(
            side='right', padx=(8, 0))
        e = ttk.Entry(r, textvariable=self.viesti, width=8)
        e.pack(side='left', fill='x', expand=True)
        e.bind('<Return>', lambda _: self.laheta_viesti())

    def laheta_viesti(self):
        teksti = yksi_rivi(self.viesti.get())
        if not teksti:
            return
        if self.viesti_admineille.get() and not teksti.startswith('/'):
            teksti = '/A ' + teksti
        if self.laheta([teksti]):
            self.viesti.set('')

    # ------------------------------------------------------------ pelaajat
    def _paivita_pelaajalista(self):
        i = self._info or {}
        uusi = [(p.get('id'), p.get('Name', '?'), False) for p in i.get('PlayerList', [])]
        uusi += [(p.get('id'), p.get('Name', '?'), True) for p in i.get('PlayerWaitList', [])]
        lista = self.pelaajalista
        if uusi == self._pelaajat and lista.size() == len(uusi):
            return
        valittu = self._valittu_pelaaja()
        self._pelaajat = uusi
        lista.delete(0, 'end')
        for numero, nimi, odottaa in uusi:
            alku = f'[{numero}] ' if numero is not None else ''
            lista.insert('end', alku + nimi + (f"  ({t('odottaa')})" if odottaa else ''))
        # valinta säilyy vain, jos sama numero ja nimi ovat yhä listalla
        for n, p in enumerate(uusi):
            if valittu and p[:2] == valittu[:2]:
                lista.selection_set(n)

    def _valittu_pelaaja(self):
        v = self.pelaajalista.curselection()
        if v and v[0] < len(self._pelaajat):
            return self._pelaajat[v[0]]
        return None

    def _pelaajan_numero(self):
        p = self._valittu_pelaaja()
        if p is None or p[0] is None:
            self.status.set(t('valitse_pelaaja'))
            return None
        return p[0]

    def pelaajalle(self, komento):
        n = self._pelaajan_numero()
        if n is not None:
            self._komento(f'{komento} {n}')

    def laheta_yksityis(self):
        n = self._pelaajan_numero()
        teksti = yksi_rivi(self.yksityisviesti.get())
        if n is not None and teksti and self.laheta([f'/{n} {teksti}']):
            self.yksityisviesti.set('')

    def potkaise(self):
        p = self._valittu_pelaaja()
        n = self._pelaajan_numero()
        if n is None:
            return
        minuutit = self._numero(self.potku_min, 0, 100000)
        if minuutit is None:
            return
        if messagebox.askyesno(t('potkaise'), t('varmista_potku', nimi=p[1], n=n, m=minuutit),
                               parent=self):
            self._komento(f'/kick {n} {minuutit}')

    # ------------------------------------------------------------ botit ja asetukset
    def lisaa_botti(self):
        nimi = yksi_rivi(self.botti_nimi.get()).replace(',', '')
        if not nimi:
            self.status.set(t('anna_botin_nimi'))
            return
        joukkue = yksi_rivi(self.botti_joukkue.get()).replace(',', '')
        osat = [self.botti_taso.get(), nimi] + ([joukkue] if joukkue else [])
        self._komento('/addbot ' + ','.join(osat))

    def poista_botti(self):
        n = self._numero(self.botti_id, 0, 1000)
        if n is not None:
            self._komento(f'/removebot {n}')

    def botin_joukkue(self):
        n = self._numero(self.botti_id, 0, 1000)
        if n is not None:
            joukkue = yksi_rivi(self.botti_joukkue.get()).replace(',', '') or 'off'
            self._komento(f'/teambot {n},{joukkue}')

    def tekstikomento(self, komento, muuttuja):
        teksti = yksi_rivi(muuttuja.get())
        if teksti:
            self._komento(f'{komento} {teksti}')

    def aseta_tauko(self):
        n = self._numero(self.tauko_min, 1, 120)
        if n is not None:
            self._komento(f'/timer {n} {yksi_rivi(self.tauko_teksti.get())}')

    def aseta_pelaajamaara(self):
        n = self._numero(self.pelaajamaara, 1, 100)
        if n is not None:
            self._komento(f'/players {n}')

    def aseta_odotus(self):
        n = self._numero(self.odotus_s, 5, 1000)
        if n is not None:
            self._komento(f'/wait {n}')

    def aseta_pelisalasana(self):
        pw = self.pelisalasana.get().strip()
        if pw:
            self._komento(f'/password {pw}', nayta='/password ••••')
