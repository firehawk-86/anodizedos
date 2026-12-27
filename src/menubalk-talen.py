#!/usr/bin/python3
"""Translations for the menu bar's own words (Files, Documents, ... when no window is active).
Debian's vala-panel-appmenu ships an empty Dutch file and nothing for our other languages. Writes overlay/usr/share/locale/*/LC_MESSAGES/vala-panel-appmenu.mo; needs msgfmt."""
import os, subprocess
K = ("_Desktop", "_Files", "_Documents", "_Music", "_Pictures", "_Video", "_Desktop Settings", "_System Settings", "_New", "_Quit", "No files", "Compact Menu")
T = {
    "nl": ("Bu_reaublad", "_Bestanden", "_Documenten", "_Muziek", "_Afbeeldingen", "_Video's", "Bu_reaubladinstellingen", "_Systeeminstellingen", "_Nieuw", "_Stoppen", "Geen bestanden", "Compact menu"),
    "de": ("_Schreibtisch", "_Dateien", "D_okumente", "_Musik", "_Bilder", "_Videos", "_Schreibtischeinstellungen", "S_ystemeinstellungen", "_Neu", "_Beenden", "Keine Dateien", "Kompaktes Menü"),
    "fr": ("_Bureau", "_Fichiers", "_Documents", "_Musique", "_Images", "_Vidéos", "Paramètres du _bureau", "Paramètres _système", "_Nouveau", "_Quitter", "Aucun fichier", "Menu compact"),
    "es": ("_Escritorio", "_Archivos", "_Documentos", "_Música", "_Imágenes", "_Vídeos", "Ajustes del _escritorio", "Ajustes del _sistema", "_Nuevo", "_Salir", "No hay archivos", "Menú compacto"),
    "it": ("_Scrivania", "_File", "_Documenti", "_Musica", "_Immagini", "_Video", "Impostazioni _scrivania", "Impostazioni di s_istema", "_Nuovo", "_Esci", "Nessun file", "Menu compatto"),
    "pt": ("Área de _trabalho", "_Ficheiros", "_Documentos", "_Música", "_Imagens", "_Vídeos", "Definições da área de _trabalho", "Definições do _sistema", "_Novo", "_Sair", "Sem ficheiros", "Menu compacto"),
    "pt_BR": ("Área de _trabalho", "_Arquivos", "_Documentos", "_Música", "_Imagens", "_Vídeos", "Configurações da área de _trabalho", "Configurações do _sistema", "_Novo", "_Sair", "Nenhum arquivo", "Menu compacto"),
    "pl": ("_Pulpit", "P_liki", "_Dokumenty", "_Muzyka", "_Obrazy", "_Wideo", "Ustawienia _pulpitu", "Ustawienia _systemu", "_Nowy", "_Zakończ", "Brak plików", "Menu kompaktowe"),
    "sv": ("_Skrivbord", "_Filer", "_Dokument", "_Musik", "_Bilder", "_Video", "_Skrivbordsinställningar", "S_ysteminställningar", "_Ny", "_Avsluta", "Inga filer", "Kompakt meny"),
    "da": ("_Skrivebord", "_Filer", "_Dokumenter", "_Musik", "_Billeder", "_Video", "_Skrivebordsindstillinger", "S_ystemindstillinger", "_Ny", "_Afslut", "Ingen filer", "Kompakt menu"),
    "nb": ("_Skrivebord", "_Filer", "_Dokumenter", "_Musikk", "_Bilder", "_Video", "_Skrivebordsinnstillinger", "S_ysteminnstillinger", "_Ny", "_Avslutt", "Ingen filer", "Kompakt meny"),
    "fi": ("_Työpöytä", "T_iedostot", "_Asiakirjat", "_Musiikki", "_Kuvat", "_Videot", "_Työpöydän asetukset", "_Järjestelmän asetukset", "_Uusi", "_Lopeta", "Ei tiedostoja", "Tiivis valikko"),
    "cs": ("_Plocha", "_Soubory", "_Dokumenty", "_Hudba", "_Obrázky", "_Videa", "Nastavení _plochy", "Nastavení _systému", "_Nový", "_Ukončit", "Žádné soubory", "Kompaktní nabídka"),
}
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../overlay/usr/share/locale")
for l, v in T.items():
    assert len(v) == len(K), l; d = f"{O}/{l}/LC_MESSAGES"; os.makedirs(d, exist_ok=True)
    keys = [w[w.index("_") + 1].lower() for w in v[:6]]
    if len(set(keys)) < 6: print(l, "same letter twice in the bar:", keys)
    po = 'msgid ""\nmsgstr "Content-Type: text/plain; charset=UTF-8\\n"\n' + "".join(f'\nmsgid "{k}"\nmsgstr "{w}"\n' for k, w in zip(K, v))
    subprocess.run(["msgfmt", "-c", "-o", f"{d}/vala-panel-appmenu.mo", "-"], input=po, text=True, check=True, stderr=subprocess.DEVNULL)
print(len(T), "languages")
