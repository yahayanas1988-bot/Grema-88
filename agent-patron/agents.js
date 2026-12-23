/* Données de l'espace Agent Patron.
   Modifiez ce fichier pour mettre à jour la page (agent-patron/index.html).
   Données réelles, relevées le 23 décembre 2026 dans MyChatBot, Metricool,
   Zapier et GitHub.
   La mise à jour n'est pas encore automatique : la date en haut de la page
   indique quand ces chiffres ont été relevés.
   Ne mettez ici aucun numéro de téléphone ni nom de client : toute personne
   qui a le lien peut voir cette page. */
window.AGENT_PATRON = {
  majLe: "2026-12-23T14:05:00Z",
  exemple: false,

  // Le premier agent est le Patron : il répartit le travail entre les autres.
  // etat : "actif" quand l'agent travaille vraiment, "pause" quand il est
  // relié mais éteint, "a-brancher" sinon.
  // taches : travail réel fait aujourd'hui.
  agents: [
    { id: "patron",   nom: "Agent Patron",    role: "Chef d'orchestre : reçoit les demandes et les confie au bon agent", etat: "a-brancher", taches: 0, couleur: "#e3a72f" },
    { id: "whatsapp", nom: "Agent WhatsApp",  role: "Veronica (MyChatBot) répond aux clients sur WhatsApp, Messenger et le site", etat: "pause", taches: 0, couleur: "#13785a" },
    { id: "reseaux",  nom: "Agent Réseaux",   role: "Prépare et programme les publications Facebook, TikTok, Instagram", etat: "a-brancher", taches: 0, couleur: "#b34a2c" },
    { id: "ventes",   nom: "Agent Ventes",    role: "Suit la boutique Grema 88 et les demandes des vendeurs",           etat: "a-brancher", taches: 0, couleur: "#2c3077" },
    { id: "recherche",nom: "Agent Recherche", role: "Cherche des idées, des prix et des nouvelles du Sahel",            etat: "a-brancher", taches: 0, couleur: "#7a5bd1" },
    { id: "rapports", nom: "Agent Rapports",  role: "Écrit le résumé du jour pour GREMA",                               etat: "a-brancher", taches: 0, couleur: "#b8740c" },
    { id: "serveur",  nom: "Agent Serveur",   role: "Relié à Claude : reçoit les demandes du Patron et les traite avec Claude", etat: "a-brancher", taches: 0, couleur: "#1d7fa8" }
  ],

  // Conversations avec des clients par jour (7 derniers jours), tous canaux.
  // Les messages personnels et les e-mails automatiques (PayPal) ne sont pas
  // comptés : ce ne sont pas des clients.
  parJour: [
    { jour: "2026-12-17", n: 0 },
    { jour: "2026-12-18", n: 0 },
    { jour: "2026-12-19", n: 0 },
    { jour: "2026-12-20", n: 0 },
    { jour: "2026-12-21", n: 0 },
    { jour: "2026-12-22", n: 0 },
    { jour: "2026-12-23", n: 0 }
  ],

  // Une tâche par agent : elle s'affiche aussi sur la fiche de l'agent.
  taches: [
    { agent: "patron",    titre: "Installer le flux n8n « Agent Patron » (4 touches de tâches)", etat: "en-attente", note: "flux unique prêt et testé (22 tests réussis) ; à coller dans n8n avec la clé Gemini" },
    { agent: "whatsapp",  titre: "Répondre aux clients sur WhatsApp, Messenger et le site", etat: "bloque", note: "éteinte : plus d'abonnement MyChatBot depuis la fin de l'essai (formule Solo : 19 $ par mois)" },
    { agent: "reseaux",   titre: "Relier Facebook et Instagram à Metricool, puis programmer les publications", etat: "en-attente", note: "TikTok et YouTube reliés ; aucune publication programmée" },
    { agent: "ventes",    titre: "Mettre en ligne les vrais produits des vendeurs", etat: "en-attente", note: "fiches d'exemple retirées le 23 décembre ; en attente des photos et des prix des vendeurs" },
    { agent: "recherche", titre: "Relever les prix du marché de Niamey", etat: "en-attente", note: "pas encore branché" },
    { agent: "rapports",  titre: "Écrire le résumé du jour pour GREMA", etat: "en-attente", note: "prévu dans le flux n8n « Agent Patron » (touche Rapport du matin)" },
    { agent: "serveur",   titre: "Recevoir les demandes du Patron et y répondre avec Claude", etat: "en-attente", note: "fonction Netlify : ne tourne pas sur GitHub Pages" }
  ],

  // Journal : événements réels, le plus récent en premier.
  journal: [
    { heure: "2026-12-23T14:05:00Z", agent: "patron",   texte: "Tableau de bord corrigé avec les données du 23 décembre." },
    { heure: "2026-12-23T14:04:00Z", agent: "whatsapp", texte: "Vérifié : Veronica est éteinte, le compte MyChatBot n'a plus d'abonnement." },
    { heure: "2026-12-23T14:03:09Z", agent: "ventes",   texte: "Fiches d'exemple retirées : la boutique invite les premiers vendeurs." },
    { heure: "2026-11-13T23:13:00Z", agent: "patron",   texte: "Site Grema88 publié sur GitHub Pages." },
    { heure: "2026-11-12T14:01:18Z", agent: "patron",   texte: "Flux n8n unique « Agent Patron » prêt et testé (22 tests réussis)." },
    { heure: "2026-11-05T15:58:00Z", agent: "patron",   texte: "Tableau de bord passé aux données réelles." },
    { heure: "2026-11-05T15:56:00Z", agent: "whatsapp", texte: "Canal e-mail retiré de Veronica : il recevait des e-mails personnels." },
    { heure: "2026-11-05T15:50:00Z", agent: "whatsapp", texte: "Veronica testée en français et en allemand : réponses correctes." },
    { heure: "2026-11-04T16:06:11Z", agent: "whatsapp", texte: "Facebook Messenger relié à Veronica." },
    { heure: "2026-11-04T16:02:32Z", agent: "whatsapp", texte: "WhatsApp relié à Veronica." },
    { heure: "2026-11-03T21:37:00Z", agent: "serveur",  texte: "Agent Serveur ajouté, prévu pour être relié à Claude." },
    { heure: "2026-11-03T21:07:05Z", agent: "whatsapp", texte: "Chat du site relié à Veronica." },
    { heure: "2026-10-29T12:35:23Z", agent: "reseaux",  texte: "Metricool relié : TikTok et YouTube." }
  ],

  // Canaux : connecte = true seulement quand le compte est vraiment relié et en marche.
  canaux: [
    { nom: "Zapier",                      connecte: true,  note: "Connecté : Google Drive, Gmail, Agenda, YouTube, Airtable, ChatGPT" },
    { nom: "WhatsApp",                    connecte: false, note: "Relié à Veronica mais éteint : plus d'abonnement MyChatBot" },
    { nom: "Facebook Messenger",          connecte: false, note: "Relié à Veronica mais éteint : plus d'abonnement MyChatBot" },
    { nom: "Publications Facebook / Instagram", connecte: false, note: "À relier dans Metricool (marque grema.11)" },
    { nom: "TikTok",                      connecte: true,  note: "Relié à Metricool (grema.11)" },
    { nom: "YouTube",                     connecte: true,  note: "Relié à Metricool" },
    { nom: "Site Grema88",                connecte: true,  note: "En ligne sur GitHub Pages ; boutique en attente des premiers produits ; chat Veronica éteint" },
    { nom: "Claude (Anthropic)",          connecte: false, note: "À relier : Agent Serveur (fonction Netlify, pas sur GitHub Pages)" }
  ]
};
