#!/usr/bin/env python3
"""Vidéos TikTok de Grema88 (format vertical 1080 x 1920, 30 images/s).

Deux usages :

  python3 grema_tiktok.py vendeurs  sortie.mp4
      Vidéo de 15 s qui invite les vendeurs du Sahel à mettre leurs produits
      sur Grema88.

  python3 grema_tiktok.py produits  produits.json  dossier_de_sortie/
      Une vidéo de 10 s par produit. produits.json contient une liste :
      [{"titre": "...", "prix": "12 000 FCFA", "ville": "Niamey",
        "vendeur": "...", "photo": "chemin/vers/photo.jpg"}]
      Les chemins de photo sont relatifs au fichier produits.json.

Les vidéos sont sans musique : ajoutez un son tendance dans l'appli TikTok,
c'est ce qui aide le plus la diffusion.
Besoins : Python 3 avec Pillow, et ffmpeg.
"""
import json
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

L, H, FPS = 1080, 1920, 30
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, "..", ".."))

# Couleurs du site Grema88
NUIT = (30, 31, 90)
NUIT_FONCE = (20, 22, 64)
CREME = (246, 239, 223)
OR = (227, 167, 47)
ARGILE = (179, 74, 44)
MALACHITE = (19, 120, 90)
VERT_WA = (31, 168, 85)

# Marges de sécurité TikTok : le haut, le bas et la droite sont couverts
# par les boutons et la légende de l'appli.
GAUCHE, DROITE = 84, L - 150
HAUT_SUR, BAS_SUR = 230, 1450


def police(graisse, taille):
    noms = {"noir": "Inter-Black.otf", "gras": "Inter-ExtraBold.otf", "fort": "Inter-Bold.otf",
            "demi": "Inter-SemiBold.otf", "moyen": "Inter-Medium.otf", "normal": "Inter-Regular.otf"}
    for dossier in ("/usr/share/fonts/opentype/inter", "/usr/share/fonts/truetype/inter"):
        chemin = os.path.join(dossier, noms[graisse])
        if os.path.exists(chemin):
            return ImageFont.truetype(chemin, taille)
    secours = "DejaVuSans-Bold.ttf" if graisse in ("noir", "gras", "fort", "demi") else "DejaVuSans.ttf"
    return ImageFont.truetype(os.path.join("/usr/share/fonts/truetype/dejavu", secours), taille)


def sortie(x):  # 0 -> 1, freinage doux
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def couper(texte, fnt, largeur):
    lignes, ligne = [], ""
    for mot in texte.split():
        essai = (ligne + " " + mot).strip()
        if fnt.getlength(essai) <= largeur or not ligne:
            ligne = essai
        else:
            lignes.append(ligne)
            ligne = mot
    if ligne:
        lignes.append(ligne)
    return lignes


def bande_wax(largeur, hauteur=90):
    """Bande de motifs wax, comme en bas de l'image de partage du site."""
    c = 45
    img = Image.new("RGB", (largeur, hauteur), NUIT_FONCE)
    d = ImageDraw.Draw(img)
    couleurs = [ARGILE, OR, MALACHITE, NUIT_FONCE, CREME]
    i = 0
    for y in range(0, hauteur, c):
        for x in range(0, largeur, c):
            fond = couleurs[(i * 7 + y // c * 3) % 5]
            motif = (i + y // c) % 3
            d.rectangle([x, y, x + c, y + c], fill=fond)
            autre = couleurs[(i * 7 + y // c * 3 + 2) % 5]
            if motif == 0:
                d.polygon([(x + c / 2, y + 5), (x + c - 5, y + c / 2), (x + c / 2, y + c - 5), (x + 5, y + c / 2)], fill=autre)
            elif motif == 1:
                for k in range(4):
                    d.rectangle([x, y + 4 + k * 11, x + c, y + 8 + k * 11], fill=autre)
            i += 1
    return img


BANDE = None


def fond():
    global BANDE
    if BANDE is None:
        BANDE = bande_wax(L)
    img = Image.new("RGB", (L, H), NUIT)
    img.paste(BANDE, (0, 0))
    img.paste(BANDE, (0, H - BANDE.height))
    return img


def texte(img, xy, chaine, fnt, couleur, t=1.0, decalage=60):
    """Écrit un texte qui glisse vers le haut et apparaît (t de 0 à 1)."""
    if t <= 0:
        return
    k = sortie(t)
    x, y = xy
    calque = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(calque).text((x, y + (1 - k) * decalage), chaine, font=fnt, fill=couleur + (int(255 * k),))
    img.paste(calque, (0, 0), calque)


def bloc(img, x, y, lignes, fnt, couleur, t, interligne=1.12, ecart=0.12):
    """Plusieurs lignes qui apparaissent l'une après l'autre. Renvoie le bas du bloc."""
    pas = int(fnt.size * interligne)
    for n, ligne in enumerate(lignes):
        texte(img, (x, y + n * pas), ligne, fnt, couleur, (t - n * ecart) / 0.5)
    return y + len(lignes) * pas


def pastille(img, x, y, chaine, fnt, fond_c, texte_c, t=1.0):
    if t <= 0:
        return 0
    k = sortie(t)
    larg = int(fnt.getlength(chaine)) + 56
    haut = int(fnt.size * 1.75)
    calque = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(calque)
    d.rounded_rectangle([x, y, x + larg, y + haut], radius=haut // 2, fill=fond_c + (int(255 * k),))
    d.text((x + 28, y + (haut - fnt.size) / 2 - fnt.size * 0.08), chaine, font=fnt, fill=texte_c + (int(255 * k),))
    img.paste(calque, (0, int((1 - k) * 30)), calque)
    return larg


def portrait(rayon):
    chemin = os.path.join(RACINE, "images", "logo.jpg")
    photo = Image.open(chemin).convert("RGB").resize((rayon * 2, rayon * 2), Image.LANCZOS)
    masque = Image.new("L", photo.size, 0)
    ImageDraw.Draw(masque).ellipse([0, 0, rayon * 2 - 1, rayon * 2 - 1], fill=255)
    rond = Image.new("RGBA", (rayon * 2 + 24, rayon * 2 + 24), (0, 0, 0, 0))
    ImageDraw.Draw(rond).ellipse([0, 0, rayon * 2 + 23, rayon * 2 + 23], fill=OR + (255,))
    rond.paste(photo, (12, 12), masque)
    return rond


# ---------------------------------------------------------------- vendeurs

def scene_marque(t):
    img = fond()
    g, h = police("noir", 190), police("demi", 58)
    larg = g.getlength("Grema") + g.getlength("88")
    x = (L - larg) / 2
    texte(img, (x, 700), "Grema", g, CREME, t / 0.6)
    texte(img, (x + g.getlength("Grema"), 700), "88", g, OR, (t - 0.15) / 0.6)
    for n, ligne in enumerate(["La place de marché", "du Sahel"]):
        w = h.getlength(ligne)
        texte(img, ((L - w) / 2, 960 + n * 72), ligne, h, CREME, (t - 0.45 - n * 0.12) / 0.5)
    return img


def scene_question(t):
    img = fond()
    titre = police("gras", 92)
    y = bloc(img, GAUCHE, 440, couper("Vous vendez au Sahel ?", titre, DROITE - GAUCHE), titre, OR, t)
    puce = police("demi", 60)
    for n, chose in enumerate(["Pagnes wax et bazin", "Parfums et encens", "Artisanat d'Agadez", "Miel, karité, épices"]):
        k = (t - 0.5 - n * 0.32) / 0.45
        yy = y + 90 + n * 150
        if k > 0:
            d = ImageDraw.Draw(img)
            a = sortie(k)
            r = 16
            d.ellipse([GAUCHE, yy + 26 - r * a, GAUCHE + 2 * r * a, yy + 26 + r * a], fill=VERT_WA)
        texte(img, (GAUCHE + 60, yy), chose, puce, CREME, k)
    return img


def scene_langues(t):
    img = fond()
    titre = police("gras", 96)
    y = bloc(img, GAUCHE, 520, couper("Mettez vos produits sur Grema88", titre, DROITE - GAUCHE), titre, CREME, t)
    sous = police("moyen", 54)
    y = bloc(img, GAUCHE, y + 60, couper("Vos clients lisent en :", sous, DROITE - GAUCHE), sous, CREME, t - 0.5)
    x = GAUCHE
    lig = 0
    for n, langue in enumerate(["français", "anglais", "arabe", "allemand"]):
        fnt = police("fort", 50)
        larg = fnt.getlength(langue) + 56
        if x + larg > DROITE:
            x, lig = GAUCHE, lig + 1
        pastille(img, int(x), int(y + 40 + lig * 110), langue, fnt, OR, NUIT_FONCE, (t - 0.9 - n * 0.18) / 0.4)
        x += larg + 22
    return img


def scene_whatsapp(t):
    img = fond()
    titre = police("gras", 88)
    y = bloc(img, GAUCHE, 440, couper("Les clients vous écrivent sur votre WhatsApp", titre, DROITE - GAUCHE), titre, CREME, t)
    # Bulle de discussion (illustration)
    k = sortie((t - 0.7) / 0.5)
    if k > 0:
        calque = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(calque)
        fnt = police("moyen", 50)
        lignes = couper("Bonjour, je veux commander ce produit vu sur Grema88.", fnt, 640)
        bx, by = GAUCHE, y + 90 + (1 - k) * 40
        haut = len(lignes) * 64 + 60
        d.rounded_rectangle([bx, by, bx + 720, by + haut], radius=36, fill=(220, 248, 198, int(255 * k)))
        for n, ligne in enumerate(lignes):
            d.text((bx + 36, by + 30 + n * 64), ligne, font=fnt, fill=(17, 27, 33, int(255 * k)))
        img.paste(calque, (0, 0), calque)
        y = by + haut
    sous = police("demi", 56)
    bloc(img, GAUCHE, y + 90, couper("Vous vendez directement, sans intermédiaire.", sous, DROITE - GAUCHE), sous, OR, t - 1.3)
    return img


def scene_appel(t):
    img = fond()
    rond = portrait(150)
    k = sortie(t / 0.5)
    if k > 0:
        petit = rond.resize((max(1, int(rond.width * (0.8 + 0.2 * k))),) * 2, Image.LANCZOS)
        a = petit.split()[3].point(lambda v: int(v * k))
        img.paste(petit, ((L - petit.width) // 2 - 40, 390 + (rond.width - petit.width) // 2), a)
    titre = police("gras", 84)
    y = bloc(img, GAUCHE, 790, couper("Envoyez-nous votre produit", titre, DROITE - GAUCHE), titre, CREME, t - 0.3)
    puce = police("demi", 56)
    for n, chose in enumerate(["1 photo", "le nom", "le prix"]):
        texte(img, (GAUCHE, y + 40 + n * 80), "•  " + chose, puce, CREME, (t - 0.7 - n * 0.2) / 0.4)
    pastille(img, GAUCHE, y + 330, "Lien dans la bio", police("gras", 60), VERT_WA, (255, 255, 255), (t - 1.4) / 0.4)
    return img


SCENES_VENDEURS = [(scene_marque, 2.6), (scene_question, 3.4), (scene_langues, 3.0), (scene_whatsapp, 3.0), (scene_appel, 3.5)]


# ----------------------------------------------------------------- produit

def couvrir(photo, larg, haut):
    r = max(larg / photo.width, haut / photo.height)
    p = photo.resize((math.ceil(photo.width * r), math.ceil(photo.height * r)), Image.LANCZOS)
    x, y = (p.width - larg) // 2, (p.height - haut) // 2
    return p.crop((x, y, x + larg, y + haut))


def lignes_titre(titre, fnt, maxi=2):
    """Le nom du produit sur deux lignes au plus, avec « … » s'il est coupé."""
    lignes = couper(titre, fnt, DROITE - GAUCHE)
    if len(lignes) <= maxi:
        return lignes
    fin = lignes[maxi - 1].split()
    while fin and fnt.getlength(" ".join(fin) + "…") > DROITE - GAUCHE:
        fin.pop()
    return lignes[:maxi - 1] + [" ".join(fin) + "…"]


def scenes_produit(prod, dossier):
    photo = Image.open(os.path.join(dossier, prod["photo"])).convert("RGB")
    haut_photo = 1100
    base = couvrir(photo, int(L * 1.1), int(haut_photo * 1.1))
    # Dégradé du bas de la photo vers le bleu nuit
    degrade = Image.new("L", (L, haut_photo), 0)
    dd = ImageDraw.Draw(degrade)
    for y in range(haut_photo - 420, haut_photo):
        dd.line([(0, y), (L, y)], fill=int(255 * ((y - (haut_photo - 420)) / 420) ** 1.4))
    nuit = Image.new("RGB", (L, haut_photo), NUIT)

    def image(t_total, duree):
        img = fond()
        z = 1 + 0.08 * (t_total / duree)  # zoom lent
        w, h = int(L * z), int(haut_photo * z)
        p = couvrir(base, w, h).crop(((w - L) // 2, (h - haut_photo) // 2, (w - L) // 2 + L, (h - haut_photo) // 2 + haut_photo))
        p = Image.composite(nuit, p, degrade)
        img.paste(p, (0, 0))
        t = t_total
        pastille(img, GAUCHE, HAUT_SUR + 10, "Boutique Grema88", police("fort", 40), NUIT_FONCE, OR, t / 0.4)
        titre = police("gras", 84)
        y = bloc(img, GAUCHE, 930, lignes_titre(prod["titre"], titre), titre, CREME, t - 0.3)
        pastille(img, GAUCHE, y + 30, prod["prix"], police("noir", 66), OR, NUIT_FONCE, (t - 0.8) / 0.4)
        infos = " · ".join(x for x in [prod.get("ville", ""), prod.get("vendeur", "")] if x)
        bas = y + 150
        if infos:
            texte(img, (GAUCHE, y + 170), infos, police("moyen", 46), CREME, (t - 1.1) / 0.4)
            bas = y + 230
        cta = max(1330, bas + 40)
        pastille(img, GAUCHE, cta, "Commandez sur WhatsApp", police("gras", 52), VERT_WA, (255, 255, 255), (t - 1.6) / 0.4)
        texte(img, (GAUCHE + 4, cta + 108), "Lien dans la bio", police("demi", 44), CREME, (t - 1.9) / 0.4)
        return img

    return image


# ------------------------------------------------------------------ rendu

def encoder(sortie_mp4, images, nb):
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{L}x{H}", "-r", str(FPS), "-i", "-",
           "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
           "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
           "-profile:v", "high", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "128k", sortie_mp4]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(nb):
        p.stdin.write(images(i).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit("ffmpeg a échoué")


def video_vendeurs(sortie_mp4):
    debuts, t0 = [], 0.0
    for _, d in SCENES_VENDEURS:
        debuts.append(t0)
        t0 += d
    total = t0
    fondu = 0.25

    def images(i):
        t = i / FPS
        n = max(k for k, d in enumerate(debuts) if d <= t)
        f, _ = SCENES_VENDEURS[n]
        img = f(t - debuts[n])
        if n > 0 and t - debuts[n] < fondu:
            avant, d_avant = SCENES_VENDEURS[n - 1]
            img = Image.blend(avant(d_avant), img, (t - debuts[n]) / fondu)
        return img

    encoder(sortie_mp4, images, int(total * FPS))
    return total


def videos_produits(fichier_json, dossier_sortie):
    dossier = os.path.dirname(os.path.abspath(fichier_json))
    produits = json.load(open(fichier_json, encoding="utf-8"))
    os.makedirs(dossier_sortie, exist_ok=True)
    faits = []
    for n, prod in enumerate(produits, 1):
        duree = 10.0
        image = scenes_produit(prod, dossier)
        nom = f"{n:02d}-" + "".join(c if c.isalnum() else "-" for c in prod["titre"].lower())[:40].strip("-") + ".mp4"
        chemin = os.path.join(dossier_sortie, nom)
        encoder(chemin, lambda i: image(i / FPS, duree), int(duree * FPS))
        faits.append(chemin)
    return faits


def apercu(sortie_png, t, quoi="vendeurs", prod=None, dossier="."):
    """Une image fixe de la vidéo, pour vérifier la mise en page."""
    if quoi == "vendeurs":
        t0 = 0.0
        for f, d in SCENES_VENDEURS:
            if t < t0 + d:
                f(t - t0).save(sortie_png)
                return
            t0 += d
        SCENES_VENDEURS[-1][0](SCENES_VENDEURS[-1][1]).save(sortie_png)
    else:
        scenes_produit(prod, dossier)(t, 10.0).save(sortie_png)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "vendeurs":
        print("vidéo de %.1f s : %s" % (video_vendeurs(sys.argv[2]), sys.argv[2]))
    elif len(sys.argv) == 4 and sys.argv[1] == "produits":
        for v in videos_produits(sys.argv[2], sys.argv[3]):
            print("vidéo :", v)
    else:
        print(__doc__)
        sys.exit(1)
