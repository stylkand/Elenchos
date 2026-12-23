// Elenchos dashboard: plain ES module, hash routing, no build step.

const FLAG_KEYS = ["top_supplier", "concentrated", "december_spike", "opaque_payees"];
const flagLabel = (f) => (FLAG_KEYS.includes(f) ? t(`flag.${f}`) : f);
// English descriptions come from the API (/api/meta); other languages from STRINGS.
const flagDescription = (f) => (lang !== "en" && STRINGS[lang][`flagdesc.${f}`]) || state.flags[f] || "";
const MONTHS = {
  en: ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
  el: ["Ιαν", "Φεβ", "Μαρ", "Απρ", "Μάι", "Ιούν", "Ιούλ", "Αύγ", "Σεπ", "Οκτ", "Νοέ", "Δεκ"],
};
const monthName = (i) => (MONTHS[lang] || MONTHS.en)[i];

// ---------------------------------------------------------------- language

// English is the default; other languages fall back to English for any missing key.
const STRINGS = {
  en: {
    "skip": "Skip to content",
    "tagline": "Financial health monitor for the municipalities of Attica",
    "nav.municipalities": "Municipalities",
    "nav.suppliers": "Suppliers",
    "search.placeholder": "Municipality, supplier or tax id",
    "foot.data": "Data: public decisions on",
    "foot.flags": "Flags are patterns worth a closer look, not findings of wrongdoing.",
    "foot.method": "How scores work",
    "flag.top_supplier": "Dominant supplier",
    "flag.concentrated": "Concentrated spending",
    "flag.december_spike": "December spike",
    "flag.opaque_payees": "Unidentified payees",
    "rank.title.all": "Attica",
    "rank.title.none": "Municipal finances",
    "rank.count.one": "1 municipality, ",
    "rank.count.many": "{n} municipalities, ",
    "rank.paid": "{amount} in published payments. ",
    "rank.flagged.none": "No warning patterns.",
    "rank.flagged.it": "It shows at least one pattern worth a closer look.",
    "rank.flagged.one": "1 shows at least one pattern worth a closer look.",
    "rank.flagged.many": "{n} show at least one pattern worth a closer look.",
    "rank.unit": "Regional unit",
    "rank.all": "All",
    "rank.filter": "Filter by name",
    "rank.hint": "Lowest scores first. Select a column heading to sort, or a row for details.",
    "rank.csv": "Download CSV",
    "map.paid": "{amount} paid",
    "map.flags.one": "1 pattern flagged",
    "map.flags.many": "{n} patterns flagged",
    "s.activity.once": "Paid once, on {date}.",
    "s.activity.one": "First paid {first}, last paid {last}.",
    "s.activity.many": "First paid {first}, last paid {last}, in {n} different years.",
    "m.ada": "ADA {ada}",
    "foot.lastrun": "Data last downloaded: {when}",
    "nf.title": "Page not found",
    "nf.text": "This address doesn't match any page of the dashboard.",
    "method.title": "How scores work",
    "method.intro": "Every payment a municipality finalises is published on Diavgeia with the supplier's tax id and the amount. Elenchos adds them up per municipality and year and measures four things:",
    "method.top": "Top supplier share",
    "method.top.d": "Share of all payments that went to the single largest supplier. Flagged at 25%.",
    "method.hhi": "Concentration (HHI)",
    "method.hhi.d": "How spread out payments are across suppliers, from 0 (spread) to 1 (one supplier). Flagged at 0.15.",
    "method.dec": "December share",
    "method.dec.d": "Share of the year's payments made in December. An even year is about 8%. Flagged at 20%, a sign of year-end rushing.",
    "method.unknown": "Unidentified payees",
    "method.unknown.d": "Share of money paid where no supplier tax id was published. Flagged at 30%.",
    "method.score": "The health score starts at 100 and loses up to 35 points for the top supplier share, 25 for concentration, 25 for the December share and 15 for unidentified payees. Large utilities, social payments and loan repayments can push the numbers up for legitimate reasons, so a flag is a prompt to look, not a conclusion.",
    "method.close": "Close",
    "search.munis": "Municipalities",
    "search.suppliers": "Suppliers",
    "search.sub.one": "{afm}, {amount} from 1 municipality",
    "search.sub.many": "{afm}, {amount} from {n} municipalities",
    "search.none": "No matches",
    "nav.label": "Sections",
    "peers.title": "Compared with similar municipalities",
    "peers.note": "These are the municipalities whose total payments were closest this year.",
    "peers.band.small": "{name} is among Attica's smaller spenders. ",
    "peers.band.medium": "{name} is among Attica's mid-sized spenders. ",
    "peers.band.large": "{name} is among Attica's larger spenders. ",
    "trend.title": "Health score over the years",
    "trend.note": "Each bar is one year's score out of 100.",
    "aw.title": "Contract awards",
    "aw.summary": "{n} awards worth {amount} in {year}. ",
    "aw.top": "The largest contractor received {share} of the awarded amount.",
    "aw.count.one": "1 award",
    "aw.count.many": "{n} awards",
    "loading": "Loading…",
    "score.title": "Health score {n} of 100",
    "err.nodata": "No data yet",
    "err.nodata.how": "Download decisions from Diavgeia and compute the scores:",
    "err.generic": "Something went wrong",
    "err.back": "Back to the ranking",
    "rank.byflag": "Filter by pattern",
    "rank.anyflag": "Every municipality",
    "rank.empty": "No municipality matches these filters.",
    "areas.title": "By regional unit",
    "areas.count": "Municipalities",
    "areas.median": "Median score",
    "areas.lowest": "Lowest",
    "areas.flagged": "Flagged",
    "map.label": "Map of municipalities coloured by health score",
    "map.good": "Score 70 and above",
    "map.warn": "40 to 69",
    "map.bad": "Below 40",
    "map.none": "No data",
    "map.hint": "Select a municipality to open it.",
    "map.failed": "The map library could not load. Check your internet connection.",
    "map.nodata": "no data",
    "map.score": "score {n}",
    "col.municipality": "Municipality",
    "col.score": "Health score",
    "col.paid": "Paid",
    "col.suppliers": "Suppliers",
    "col.top": "Top supplier",
    "col.december": "December",
    "col.flags": "Flags",
    "m.crumb": "All municipalities, {year}",
    "m.download": "Download all {n} payments (CSV)",
    "m.scoreLabel": "Health score out of 100, {year}",
    "m.paid": "Paid to suppliers",
    "m.payments": "Payments",
    "m.suppliers": "Suppliers",
    "m.top1": "Largest supplier's share",
    "m.top5": "Top 5 suppliers' share",
    "m.december": "Paid in December",
    "m.unknown": "Unidentified payees",
    "m.awards": "Contract awards",
    "m.noflags": "No warning patterns for this year.",
    "m.coverage": "Payments were found for {n} of 12 months. Totals may be incomplete, for example if the year is still running or some decisions were not published.",
    "m.monthly": "Payments by month",
    "m.monthlyNote": "December is highlighted, in red when it reaches 20% of the year. Bars far above the dashed line mean spending was bunched into that month.",
    "m.topSuppliers": "Largest suppliers",
    "m.topSuppliersNote": "Share of everything the municipality paid this year.",
    "m.largest": "Largest single payments",
    "m.largestNote": "Select a payee to see all their payments, or the ADA to open the decision on Diavgeia.",
    "m.unidentified": "Unidentified payee",
    "s.paid.one": "Paid {amount} by 1 municipality in {year}.",
    "s.paid.many": "Paid {amount} by {n} municipalities in {year}.",
    "s.nopay": "No payments found in {year}.",
    "s.awarded": " Awarded contracts worth {amount}.",
    "s.crumb": "All suppliers, {year}",
    "s.taxid": "Tax id {afm}. ",
    "s.who": "Who pays this supplier",
    "s.whoNote": "Share = this supplier's part of everything that municipality paid.",
    "s.monthly": "Payments to this supplier by month",
    "s.monthlyNote": "All municipalities together. The dashed line is an even spread over the year.",
    "s.awards": "Contract awards",
    "s.recent": "Recent payments",
    "s.payments": "{n} payments",
    "sl.title": "Largest suppliers, {year}",
    "sl.lede": "Suppliers paid the most across all loaded municipalities. Utilities and large service contracts usually top this list.",
    "sl.supplier": "Supplier",
    "sl.paid": "Paid",
    "sl.payments": "Payments",
    "sl.munis": "Municipalities",
  },
  el: {
    "skip": "Μετάβαση στο περιεχόμενο",
    "tagline": "Παρακολούθηση οικονομικής υγείας των δήμων της Αττικής",
    "nav.municipalities": "Δήμοι",
    "nav.suppliers": "Προμηθευτές",
    "search.placeholder": "Δήμος, προμηθευτής ή ΑΦΜ",
    "foot.data": "Πηγή: δημόσιες αποφάσεις στη",
    "foot.flags": "Οι επισημάνσεις δείχνουν μοτίβα που αξίζει να εξεταστούν, όχι ευρήματα παρατυπίας.",
    "foot.method": "Πώς υπολογίζεται ο δείκτης",
    "flag.top_supplier": "Κυρίαρχος προμηθευτής",
    "flag.concentrated": "Συγκεντρωμένες δαπάνες",
    "flag.december_spike": "Αιχμή Δεκεμβρίου",
    "flag.opaque_payees": "Αταύτιστοι δικαιούχοι",
    "rank.title.all": "Αττική",
    "rank.title.none": "Οικονομικά δήμων",
    "rank.count.one": "1 δήμος, ",
    "rank.count.many": "{n} δήμοι, ",
    "rank.paid": "{amount} σε δημοσιευμένες πληρωμές. ",
    "rank.flagged.none": "Κανένα προειδοποιητικό μοτίβο.",
    "rank.flagged.it": "Εμφανίζει τουλάχιστον ένα μοτίβο που αξίζει προσοχή.",
    "rank.flagged.one": "1 εμφανίζει τουλάχιστον ένα μοτίβο που αξίζει προσοχή.",
    "rank.flagged.many": "{n} εμφανίζουν τουλάχιστον ένα μοτίβο που αξίζει προσοχή.",
    "rank.unit": "Περιφερειακή ενότητα",
    "rank.all": "Όλες",
    "rank.filter": "Φίλτρο ονόματος",
    "rank.hint": "Χαμηλότερος δείκτης πρώτα. Επιλέξτε επικεφαλίδα στήλης για ταξινόμηση ή γραμμή για λεπτομέρειες.",
    "rank.csv": "Λήψη CSV",
    "map.paid": "Πληρωμές {amount}",
    "map.flags.one": "1 επισήμανση",
    "map.flags.many": "{n} επισημάνσεις",
    "s.activity.once": "Μία πληρωμή, στις {date}.",
    "s.activity.one": "Πρώτη πληρωμή {first}, τελευταία {last}.",
    "s.activity.many": "Πρώτη πληρωμή {first}, τελευταία {last}, σε {n} διαφορετικά έτη.",
    "m.ada": "ΑΔΑ {ada}",
    "foot.lastrun": "Τελευταία λήψη δεδομένων: {when}",
    "nf.title": "Η σελίδα δεν βρέθηκε",
    "nf.text": "Αυτή η διεύθυνση δεν αντιστοιχεί σε καμία σελίδα του πίνακα.",
    "method.title": "Πώς υπολογίζεται ο δείκτης",
    "method.intro": "Κάθε πληρωμή που οριστικοποιεί ένας δήμος δημοσιεύεται στη Διαύγεια με τον ΑΦΜ του προμηθευτή και το ποσό. Το Elenchos τις αθροίζει ανά δήμο και έτος και μετρά τέσσερα πράγματα:",
    "method.top": "Μερίδιο μεγαλύτερου προμηθευτή",
    "method.top.d": "Το μερίδιο όλων των πληρωμών που πήγε στον μεγαλύτερο προμηθευτή. Επισήμανση από 25%.",
    "method.hhi": "Συγκέντρωση (HHI)",
    "method.hhi.d": "Πόσο μοιρασμένες είναι οι πληρωμές στους προμηθευτές, από 0 (διασπορά) έως 1 (ένας προμηθευτής). Επισήμανση από 0,15.",
    "method.dec": "Μερίδιο Δεκεμβρίου",
    "method.dec.d": "Το μερίδιο των πληρωμών του έτους που έγιναν τον Δεκέμβριο. Σε ομοιόμορφο έτος είναι περίπου 8%. Επισήμανση από 20%, ένδειξη βιασύνης στο τέλος του έτους.",
    "method.unknown": "Αταύτιστοι δικαιούχοι",
    "method.unknown.d": "Το μερίδιο των χρημάτων που πληρώθηκε χωρίς δημοσιευμένο ΑΦΜ προμηθευτή. Επισήμανση από 30%.",
    "method.score": "Ο δείκτης υγείας ξεκινά από 100 και χάνει έως 35 μονάδες για το μερίδιο του μεγαλύτερου προμηθευτή, 25 για τη συγκέντρωση, 25 για το μερίδιο Δεκεμβρίου και 15 για τους αταύτιστους δικαιούχους. Μεγάλοι πάροχοι ενέργειας, κοινωνικές παροχές και αποπληρωμές δανείων μπορούν να αυξήσουν τους αριθμούς για νόμιμους λόγους, γι' αυτό μια επισήμανση είναι αφορμή για έλεγχο, όχι συμπέρασμα.",
    "method.close": "Κλείσιμο",
    "search.munis": "Δήμοι",
    "search.suppliers": "Προμηθευτές",
    "search.sub.one": "{afm}, {amount} από 1 δήμο",
    "search.sub.many": "{afm}, {amount} από {n} δήμους",
    "search.none": "Δεν βρέθηκαν αποτελέσματα",
    "nav.label": "Ενότητες",
    "peers.title": "Σύγκριση με παρόμοιους δήμους",
    "peers.note": "Είναι οι δήμοι με τις πλησιέστερες συνολικές πληρωμές φέτος.",
    "peers.band.small": "Ο δήμος {name} είναι από τους δήμους της Αττικής με τις μικρότερες δαπάνες. ",
    "peers.band.medium": "Ο δήμος {name} είναι από τους δήμους της Αττικής με μεσαίες δαπάνες. ",
    "peers.band.large": "Ο δήμος {name} είναι από τους δήμους της Αττικής με τις μεγαλύτερες δαπάνες. ",
    "trend.title": "Ο δείκτης υγείας ανά έτος",
    "trend.note": "Κάθε στήλη είναι ο δείκτης ενός έτους, στα 100.",
    "aw.title": "Αναθέσεις συμβάσεων",
    "aw.summary": "{n} αναθέσεις αξίας {amount} το {year}. ",
    "aw.top": "Ο μεγαλύτερος ανάδοχος έλαβε το {share} του ποσού των αναθέσεων.",
    "aw.count.one": "1 ανάθεση",
    "aw.count.many": "{n} αναθέσεις",
    "loading": "Φόρτωση…",
    "score.title": "Δείκτης υγείας {n} στα 100",
    "err.nodata": "Δεν υπάρχουν ακόμη δεδομένα",
    "err.nodata.how": "Κατεβάστε τις αποφάσεις από τη Διαύγεια και υπολογίστε τους δείκτες:",
    "err.generic": "Κάτι πήγε στραβά",
    "err.back": "Πίσω στην κατάταξη",
    "rank.byflag": "Φίλτρο ανά μοτίβο",
    "rank.anyflag": "Όλοι οι δήμοι",
    "rank.empty": "Κανένας δήμος δεν ταιριάζει με αυτά τα φίλτρα.",
    "areas.title": "Ανά περιφερειακή ενότητα",
    "areas.count": "Δήμοι",
    "areas.median": "Διάμεσος δείκτης",
    "areas.lowest": "Χαμηλότερος",
    "areas.flagged": "Με επισημάνσεις",
    "map.label": "Χάρτης δήμων χρωματισμένος με βάση τον δείκτη υγείας",
    "map.good": "Δείκτης 70 και άνω",
    "map.warn": "40 έως 69",
    "map.bad": "Κάτω από 40",
    "map.none": "Χωρίς δεδομένα",
    "map.hint": "Επιλέξτε δήμο για να τον ανοίξετε.",
    "map.failed": "Η βιβλιοθήκη χάρτη δεν φορτώθηκε. Ελέγξτε τη σύνδεσή σας.",
    "map.nodata": "χωρίς δεδομένα",
    "map.score": "δείκτης {n}",
    "col.municipality": "Δήμος",
    "col.score": "Δείκτης υγείας",
    "col.paid": "Πληρωμές",
    "col.suppliers": "Προμηθευτές",
    "col.top": "Μεγαλύτερος",
    "col.december": "Δεκέμβριος",
    "col.flags": "Επισημάνσεις",
    "flagdesc.top_supplier": "Ένας προμηθευτής έλαβε το 25% ή περισσότερο των πληρωμών",
    "flagdesc.concentrated": "Οι πληρωμές συγκεντρώνονται σε λίγους προμηθευτές (HHI 0,15 ή μεγαλύτερο)",
    "flagdesc.december_spike": "Το 20% ή περισσότερο των πληρωμών του έτους έγινε τον Δεκέμβριο",
    "flagdesc.opaque_payees": "Το 30% ή περισσότερο των χρημάτων πήγε σε δικαιούχους χωρίς δημοσιευμένο ΑΦΜ",
    "m.crumb": "Όλοι οι δήμοι, {year}",
    "m.download": "Λήψη όλων των {n} πληρωμών (CSV)",
    "m.scoreLabel": "Δείκτης υγείας στα 100, {year}",
    "m.paid": "Πληρωμές σε προμηθευτές",
    "m.payments": "Αριθμός πληρωμών",
    "m.suppliers": "Προμηθευτές",
    "m.top1": "Μερίδιο μεγαλύτερου προμηθευτή",
    "m.top5": "Μερίδιο 5 μεγαλύτερων",
    "m.december": "Πληρωμές Δεκεμβρίου",
    "m.unknown": "Αταύτιστοι δικαιούχοι",
    "m.awards": "Αναθέσεις συμβάσεων",
    "m.noflags": "Κανένα προειδοποιητικό μοτίβο για αυτό το έτος.",
    "m.coverage": "Βρέθηκαν πληρωμές για {n} από τους 12 μήνες. Τα σύνολα ίσως είναι ελλιπή, π.χ. αν το έτος δεν έχει κλείσει ή κάποιες αποφάσεις δεν αναρτήθηκαν.",
    "m.monthly": "Πληρωμές ανά μήνα",
    "m.monthlyNote": "Ο Δεκέμβριος επισημαίνεται, με κόκκινο όταν φτάνει το 20% του έτους. Μπάρες πολύ πάνω από τη διακεκομμένη γραμμή δείχνουν συσσώρευση δαπανών.",
    "m.topSuppliers": "Μεγαλύτεροι προμηθευτές",
    "m.topSuppliersNote": "Μερίδιο επί του συνόλου των πληρωμών του δήμου για το έτος.",
    "m.largest": "Μεγαλύτερες πληρωμές",
    "m.largestNote": "Επιλέξτε δικαιούχο για όλες τις πληρωμές του ή τον ΑΔΑ για την απόφαση στη Διαύγεια.",
    "m.unidentified": "Αταύτιστος δικαιούχος",
    "s.paid.one": "Πληρώθηκε {amount} από 1 δήμο το {year}.",
    "s.paid.many": "Πληρώθηκε {amount} από {n} δήμους το {year}.",
    "s.nopay": "Δεν βρέθηκαν πληρωμές το {year}.",
    "s.awarded": " Αναθέσεις συνολικής αξίας {amount}.",
    "s.crumb": "Όλοι οι προμηθευτές, {year}",
    "s.taxid": "ΑΦΜ {afm}. ",
    "s.who": "Ποιοι δήμοι πληρώνουν αυτόν τον προμηθευτή",
    "s.whoNote": "Μερίδιο = το ποσοστό του προμηθευτή επί όλων των πληρωμών του δήμου.",
    "s.monthly": "Πληρωμές προς τον προμηθευτή ανά μήνα",
    "s.monthlyNote": "Όλοι οι δήμοι μαζί. Η διακεκομμένη γραμμή είναι η ομοιόμορφη κατανομή στο έτος.",
    "s.awards": "Αναθέσεις συμβάσεων",
    "s.recent": "Πρόσφατες πληρωμές",
    "s.payments": "{n} πληρωμές",
    "sl.title": "Μεγαλύτεροι προμηθευτές, {year}",
    "sl.lede": "Οι προμηθευτές με τις περισσότερες πληρωμές σε όλους τους δήμους. Συνήθως προηγούνται οι πάροχοι ενέργειας και μεγάλες συμβάσεις υπηρεσιών.",
    "sl.supplier": "Προμηθευτής",
    "sl.paid": "Πληρωμές",
    "sl.payments": "Αριθμός",
    "sl.munis": "Δήμοι",
    "area.Central Athens": "Κεντρικός Τομέας Αθηνών",
    "area.North Athens": "Βόρειος Τομέας Αθηνών",
    "area.West Athens": "Δυτικός Τομέας Αθηνών",
    "area.South Athens": "Νότιος Τομέας Αθηνών",
    "area.Piraeus": "Πειραιάς",
    "area.Islands": "Νήσοι",
    "area.East Attica": "Ανατολική Αττική",
    "area.West Attica": "Δυτική Αττική",
  },
};

// Regional units are stored in English; show them in the current language.
function areaName(a) { return a ? t(`area.${a}`).replace(/^area\./, "") : ""; }

function storedLang() {
  try { return localStorage.getItem("elenchos.lang") || "en"; } catch { return "en"; }
}

let lang = storedLang();

function t(key, vars = {}) {
  const s = (STRINGS[lang] && STRINGS[lang][key]) ?? STRINGS.en[key] ?? key;
  return s.replace(/\{(\w+)\}/g, (_, k) => (vars[k] ?? ""));
}

// Translate the fixed parts of the page (header, footer) marked with data-i18n.
function applyStaticText() {
  document.documentElement.lang = lang;
  document.querySelectorAll("[data-i18n]").forEach((n) => { n.textContent = t(n.dataset.i18n); });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((n) => { n.placeholder = t(n.dataset.i18nPlaceholder); });
  document.querySelectorAll("[data-i18n-aria-label]").forEach((n) => { n.setAttribute("aria-label", t(n.dataset.i18nAriaLabel)); });
}

const state = { years: [], year: null, flags: {}, areas: [], area: "", flag: "", filter: "", sort: { key: "score", dir: 1 } };
const $ = (s) => document.querySelector(s);
// Number formats follow the interface language: 1,234.5 in English, 1.234,5 in Greek.
const locale = () => (lang === "el" ? "el-GR" : "en-GB");
const eur = { format: (v) => new Intl.NumberFormat(locale(), { style: "currency", currency: "EUR", maximumFractionDigits: 0 }).format(v) };
const int = { format: (v) => new Intl.NumberFormat(locale()).format(v) };
const dec1 = (v) => new Intl.NumberFormat(locale(), { maximumFractionDigits: 1, minimumFractionDigits: 1 }).format(v);
const eurShort = (v) => {
  if (v >= 1e6) return lang === "el" ? `${dec1(v / 1e6)} εκ. €` : `€${dec1(v / 1e6)}m`;
  if (v >= 1e3) return lang === "el" ? `${int.format(Math.round(v / 1e3))} χιλ. €` : `€${Math.round(v / 1e3)}k`;
  return eur.format(v);
};
const pct = (v) => (!v ? "0%" : `${new Intl.NumberFormat(locale(), { maximumFractionDigits: v >= 0.1 ? 0 : 1, minimumFractionDigits: v >= 0.1 ? 0 : 1 }).format(100 * v)}%`);

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === undefined || v === null || v === false) continue;
    if (k === "class") node.className = v;
    else if (k === "style") node.style.cssText = v;
    else if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
    else node.setAttribute(k, v === true ? "" : v);
  }
  for (const c of children.flat()) {
    if (c === null || c === undefined || c === false) continue;
    node.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
  return node;
}

function svg(tag, attrs = {}, ...children) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  for (const c of children.flat()) if (c != null) node.append(c instanceof Node ? c : document.createTextNode(String(c)));
  return node;
}

class ApiError extends Error {
  constructor(status, message) { super(message); this.status = status; }
}

async function api(path) {
  const sep = path.includes("?") ? "&" : "?";
  const res = await fetch(state.year ? `${path}${sep}year=${state.year}` : path);
  if (!res.ok) {
    let msg = res.statusText;
    try { msg = (await res.json()).error || msg; } catch { /* not JSON */ }
    throw new ApiError(res.status, msg);
  }
  return res.json();
}

// "ΔΗΜΟΣ ΑΘΗΝΑΙΩΝ" -> "Αθηναίων"-style display: drop the prefix, keep the rest as published.
function muniName(label) {
  return (label || "").replace(/^(ΔΗΜΟΣ|Δήμος|Δημος)\s+/u, "");
}

// Lower-case and strip accents so "αλιμου" matches "ΑΛΙΜΟΥ" and "Αλίμου".
function fold(s) {
  return (s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/ς/g, "σ");
}

function scoreClass(s) { return s >= 70 ? "s-good" : s >= 40 ? "s-warn" : "s-bad"; }

function scoreBadge(s) {
  return el("span", { class: `score ${scoreClass(s)}`, title: t("score.title", { n: s }) },
    String(s), el("span", { class: "meter" }, el("span", { style: `width:${s}%` })));
}

function changeBadge(score, prev) {
  if (prev === null || prev === undefined) return null;
  const d = score - prev;
  if (d === 0) return el("span", { class: "delta flat", title: `Same as last year (${prev})` }, "=");
  return el("span", { class: `delta ${d > 0 ? "up" : "down"}`, title: `Last year: ${prev}` },
    `${d > 0 ? "▲" : "▼"} ${Math.abs(d)}`);
}

function shareCell(v) {
  return el("span", { class: "share" }, pct(v), el("span", { class: "bar" }, el("span", { style: `width:${Math.min(100, 100 * v)}%` })));
}

function diavgeiaUrl(ada) { return `https://diavgeia.gov.gr/decision/view/${encodeURIComponent(ada)}`; }

function view(...nodes) {
  // Optional sections are passed as null/false; drop them instead of printing "null".
  $("#view").replaceChildren(...nodes.filter((n) => n !== null && n !== undefined && n !== false));
  window.scrollTo(0, 0);
}

// After navigating, move keyboard focus to the new content so screen readers start there.
function focusView() { $("#view").focus({ preventScroll: true }); }

function setTitle(text) { document.title = text ? `${text} | Elenchos` : "Elenchos"; }

function renderNotFound() {
  setTitle(t("nf.title"));
  view(el("div", { class: "empty" }, el("h1", {}, t("nf.title")), el("p", {}, t("nf.text")),
    el("a", { class: "button", href: "#/" }, t("err.back"))));
}

function showError(err) {
  if (err.status === 503) {
    view(el("div", { class: "empty" }, el("h1", {}, t("err.nodata")),
      el("p", {}, t("err.nodata.how")), el("pre", {}, "make ingest")));
  } else {
    view(el("div", { class: "empty" }, el("h1", {}, t("err.generic")), el("p", {}, err.message),
      el("a", { class: "button", href: "#/" }, t("err.back"))));
  }
}

// ---------------------------------------------------------------- ranking

async function renderRanking() {
  const data = await api("/api/municipalities");
  const all = data.municipalities;
  const needle = fold(state.filter);
  const filtered = all.filter((r) => (!state.area || r.area === state.area) && (!needle || fold(r.name).includes(needle))
    && (!state.flag || r.flags.includes(state.flag)));
  const { key, dir } = state.sort;
  const rows = [...filtered].sort((a, b) => {
    const x = a[key], y = b[key];
    const c = typeof x === "string" ? x.localeCompare(y, "el") : (x ?? -1) - (y ?? -1);
    return c * dir || a.name.localeCompare(b.name, "el");
  });
  const sortTh = (label, k, cls) => el("th", { class: cls, "aria-sort": key === k ? (dir > 0 ? "ascending" : "descending") : "none" },
    el("button", { type: "button", class: "sort", onclick: () => {
      state.sort = { key: k, dir: key === k ? -dir : (k === "name" || k === "score" ? 1 : -1) };
      renderRanking();
    } }, label, key === k ? (dir > 0 ? " ↑" : " ↓") : ""));
  const flagged = rows.filter((r) => r.flags.length).length;
  const hasAreas = all.some((r) => r.area);
  const heading = `${state.area ? areaName(state.area) : t(hasAreas ? "rank.title.all" : "rank.title.none")}, ${data.year}`;
  setTitle(heading);
  const areaChip = (value, label) => el("button", {
    type: "button", class: "chip", "aria-pressed": String(state.area === value),
    onclick: () => {
      state.area = value;
      // Keep the choice in the address so the view can be bookmarked or shared.
      history.replaceState(null, "", rankingHash());
      renderRanking();
    },
  }, label);
  const flagCounts = Object.fromEntries(FLAG_KEYS.map((f) => [f, all.filter((r) => (!state.area || r.area === state.area) && r.flags.includes(f)).length]));
  const flagChip = (value, label) => el("button", {
    type: "button", class: "chip", "aria-pressed": String(state.flag === value),
    onclick: () => { state.flag = state.flag === value ? "" : value; history.replaceState(null, "", rankingHash()); renderRanking(); },
  }, label);
  view(
    el("h1", {}, heading),
    el("p", { class: "lede" },
      rows.length === 1 ? t("rank.count.one") : t("rank.count.many", { n: rows.length }),
      t("rank.paid", { amount: eurShort(rows.reduce((a, r) => a + r.total_paid, 0)) }),
      !flagged ? t("rank.flagged.none")
        : flagged === rows.length && rows.length === 1 ? t("rank.flagged.it")
        : flagged === 1 ? t("rank.flagged.one") : t("rank.flagged.many", { n: flagged })),
    hasAreas ? el("div", { class: "chips", role: "group", "aria-label": t("rank.unit") },
      areaChip("", t("rank.all")), ...state.areas.map((a) => areaChip(a, areaName(a)))) : null,
    el("div", { class: "chips", role: "group", "aria-label": t("rank.byflag") },
      flagChip("", t("rank.anyflag")),
      ...FLAG_KEYS.filter((f) => flagCounts[f] || state.flag === f).map((f) => flagChip(f, `${flagLabel(f)} (${flagCounts[f]})`))),
    mapPanel(),
    el("div", { class: "toolbar" },
      el("label", { class: "filter" }, el("span", { class: "sr-only" }, t("rank.filter")),
        el("input", { type: "search", placeholder: t("rank.filter"), value: state.filter, oninput: (e) => {
          state.filter = e.target.value;
          clearTimeout(state.filterTimer);
          state.filterTimer = setTimeout(() => { renderRanking().then(() => {
            const i = document.querySelector(".filter input"); i.focus(); i.setSelectionRange(i.value.length, i.value.length);
          }); }, 150);
        } })),
      el("span", { class: "muted" }, t("rank.hint")),
      el("a", { class: "button", href: `/api/export.csv?year=${data.year}`, download: true }, t("rank.csv"))),
    el("table", {},
      el("thead", {}, el("tr", {},
        sortTh(t("col.municipality"), "name"), hasAreas ? el("th", { class: "hide-sm" }, t("rank.unit")) : null,
        sortTh(t("col.score"), "score"), sortTh(t("col.paid"), "total_paid", "num"),
        sortTh(t("col.suppliers"), "suppliers", "num hide-sm"), sortTh(t("col.top"), "top1_share", "num"),
        sortTh(t("col.december"), "december_share", "num hide-sm"), el("th", { class: "hide-sm" }, t("col.flags")))),
      el("tbody", {}, rows.map((r) => el("tr", { class: "link", onclick: () => { location.hash = `#/m/${r.uid}`; } },
        el("td", {}, el("a", { href: `#/m/${r.uid}` }, muniName(r.name))),
        hasAreas ? el("td", { class: "muted hide-sm" }, areaName(r.area)) : null,
        el("td", {}, scoreBadge(r.score), changeBadge(r.score, r.prev_score)),
        el("td", { class: "num" }, eurShort(r.total_paid)),
        el("td", { class: "num hide-sm" }, int.format(r.suppliers)),
        el("td", { class: "num" }, shareCell(r.top1_share)),
        el("td", { class: "num hide-sm" }, pct(r.december_share)),
        el("td", { class: "hide-sm" }, r.flags.map((f) => el("span", { class: "flag" }, flagLabel(f)))),
      )))),
    rows.length ? null : el("p", { class: "no-match" }, t("rank.empty")),
    hasAreas && !state.area && !state.flag && !needle ? await areaSummary(data.year, areaChip) : null
  );
  updateMap(data.year);
}

// The ranking's filters live in the address so a filtered view can be bookmarked or shared.
function rankingHash() {
  const q = new URLSearchParams();
  if (state.area) q.set("area", state.area);
  if (state.flag) q.set("flag", state.flag);
  return q.toString() ? `#/?${q}` : "#/";
}

async function areaSummary(year, chipFor) {
  let rows;
  try { rows = (await api(`/api/areas?year=${year}`)).areas; } catch { return null; }
  if (rows.length < 2) return null;
  // Reuse the area chip behaviour (state, address bar, re-render) by clicking a throwaway chip.
  const pick = (a) => chipFor(a, "").click();
  return el("section", { class: "panel area-summary" },
    el("h2", {}, t("areas.title")),
    el("table", {},
      el("thead", {}, el("tr", {},
        el("th", {}, t("rank.unit")), el("th", { class: "num" }, t("areas.count")),
        el("th", {}, t("areas.median")), el("th", { class: "num hide-sm" }, t("areas.lowest")),
        el("th", { class: "num" }, t("col.paid")), el("th", { class: "num hide-sm" }, t("areas.flagged")))),
      el("tbody", {}, rows.map((a) => el("tr", { class: "link", onclick: () => pick(a.area) },
        el("td", {}, el("a", { href: `#/?area=${encodeURIComponent(a.area)}`, onclick: (e) => { e.preventDefault(); pick(a.area); } }, areaName(a.area))),
        el("td", { class: "num" }, int.format(a.municipalities)),
        el("td", {}, scoreBadge(a.median_score)),
        el("td", { class: "num hide-sm" }, int.format(a.min_score)),
        el("td", { class: "num" }, eurShort(a.total_paid)),
        el("td", { class: "num hide-sm" }, int.format(a.flagged)))))));
}

// ---------------------------------------------------------------- map

const SCORE_COLORS = { good: "#11704f", warn: "#d08a1e", bad: "#b42318", none: "#c3cbd3" };
const mapState = { el: null, map: null, ready: null, year: null, data: null, popup: null };

function fcBounds(features) {
  let w = 180, s = 90, e = -180, n = -90;
  const walk = (c) => {
    if (typeof c[0] === "number") { w = Math.min(w, c[0]); e = Math.max(e, c[0]); s = Math.min(s, c[1]); n = Math.max(n, c[1]); }
    else c.forEach(walk);
  };
  features.forEach((f) => walk(f.geometry.coordinates));
  return w <= e ? [[w, s], [e, n]] : null;
}

function mapPanel() {
  if (!mapState.el) {
    mapState.el = el("section", { class: "panel map-panel" },
      el("div", { class: "map", role: "region", "aria-label": "Map of municipalities coloured by health score" }),
      el("div", { class: "map-foot" },
        el("span", { class: "key" }, el("i", { style: `background:${SCORE_COLORS.good}` }), el("span", { "data-i18n": "map.good" })),
        el("span", { class: "key" }, el("i", { style: `background:${SCORE_COLORS.warn}` }), el("span", { "data-i18n": "map.warn" })),
        el("span", { class: "key" }, el("i", { style: `background:${SCORE_COLORS.bad}` }), el("span", { "data-i18n": "map.bad" })),
        el("span", { class: "key" }, el("i", { style: `background:${SCORE_COLORS.none}` }), el("span", { "data-i18n": "map.none" })),
        el("span", { "data-i18n": "map.hint" })));
  }
  // The panel is reused between visits, so refresh its text for the current language.
  mapState.el.querySelector(".map").setAttribute("aria-label", t("map.label"));
  mapState.el.querySelectorAll("[data-i18n]").forEach((n) => { n.textContent = t(n.dataset.i18n); });
  return mapState.el;
}

async function updateMap(year) {
  const panel = mapPanel();
  const box = panel.querySelector(".map");
  if (!window.maplibregl) {
    box.replaceChildren(el("p", { class: "map-msg" }, t("map.failed")));
    return;
  }
  if (mapState.year !== year) {
    try { mapState.data = await api("/api/map"); } catch { mapState.data = { features: [] }; }
    mapState.year = year;
  }
  if (!mapState.data.features.length) {
    panel.hidden = true;  // borders not loaded yet: `make map`
    return;
  }
  panel.hidden = false;
  if (!mapState.map) {
    mapState.map = new maplibregl.Map({
      container: box,
      style: "https://tiles.openfreemap.org/styles/positron",
      bounds: fcBounds(mapState.data.features),
      fitBoundsOptions: { padding: 24 },
      attributionControl: { compact: true },
    });
    mapState.map.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right");
    mapState.popup = new maplibregl.Popup({ closeButton: false, closeOnClick: false, offset: 6 });
    mapState.ready = new Promise((resolve) => mapState.map.on("load", () => {
      const m = mapState.map;
      m.addSource("munis", { type: "geojson", data: mapState.data });
      m.addLayer({
        id: "muni-fill", type: "fill", source: "munis",
        paint: {
          "fill-color": ["case", ["==", ["get", "score"], null], SCORE_COLORS.none,
            ["<", ["get", "score"], 40], SCORE_COLORS.bad,
            ["<", ["get", "score"], 70], SCORE_COLORS.warn, SCORE_COLORS.good],
          "fill-opacity": 0.6,
        },
      });
      m.addLayer({ id: "muni-line", type: "line", source: "munis", paint: { "line-color": "#ffffff", "line-width": 1 } });
      m.on("click", "muni-fill", (e) => { location.hash = `#/m/${e.features[0].properties.uid}`; });
      m.on("mousemove", "muni-fill", (e) => {
        m.getCanvas().style.cursor = "pointer";
        const p = e.features[0].properties;
        // MapLibre turns null properties into the string "null".
        const has = (v) => v !== null && v !== undefined && v !== "null";
        const score = has(p.score) ? t("map.score", { n: p.score }) : t("map.nodata");
        const flags = Number(p.flags) || 0;
        mapState.popup.setLngLat(e.lngLat).setDOMContent(
          el("div", { class: "map-tip" }, el("strong", {}, muniName(p.name)),
            el("div", {}, score),
            has(p.total_paid) ? el("div", {}, t("map.paid", { amount: eurShort(Number(p.total_paid)) })) : null,
            flags ? el("div", { class: "tip-flags" }, t(flags === 1 ? "map.flags.one" : "map.flags.many", { n: flags })) : null)).addTo(m);
      });
      m.on("mouseleave", "muni-fill", () => { m.getCanvas().style.cursor = ""; mapState.popup.remove(); });
      resolve();
    }));
  }
  await mapState.ready;
  const m = mapState.map;
  m.getSource("munis").setData(mapState.data);
  m.resize();
  // Dim municipalities outside the selected regional unit and zoom to it.
  const sel = state.area;
  m.setPaintProperty("muni-fill", "fill-opacity", sel ? ["case", ["==", ["get", "area"], sel], 0.7, 0.12] : 0.6);
  const feats = sel ? mapState.data.features.filter((f) => f.properties.area === sel) : mapState.data.features;
  const b = fcBounds(feats);
  const still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (b) m.fitBounds(b, { padding: 24, duration: still ? 0 : 400 });
}

// ---------------------------------------------------------------- municipality

function monthChart(months, total) {
  const W = 720, H = 220, pad = { l: 8, r: 8, t: 16, b: 26 };
  const max = Math.max(...months.map((m) => m.paid), total / 12) * 1.1 || 1;
  const bw = (W - pad.l - pad.r) / 12;
  const y = (v) => pad.t + (H - pad.t - pad.b) * (1 - v / max);
  const even = y(total / 12);
  const decHot = total && months[11].paid / total >= 0.2;
  return svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img",
    "aria-label": `Monthly payments. December ${pct(total ? months[11].paid / total : 0)} of the year.` },
    months.map((m, i) => {
      const h = H - pad.b - y(m.paid);
      return svg("g", {},
        svg("rect", { x: pad.l + i * bw + 4, y: y(m.paid), width: bw - 8, height: Math.max(0, h), rx: 2,
          class: i === 11 ? `bar-dec${decHot ? " hot" : ""}` : "bar-month" },
          svg("title", {}, `${monthName(i)}: ${eur.format(m.paid)} in ${int.format(m.payments)} payments`)),
        svg("text", { x: pad.l + i * bw + bw / 2, y: H - 8, "text-anchor": "middle" }, monthName(i)));
    }),
    svg("line", { x1: pad.l, x2: W - pad.r, y1: even, y2: even, class: "even" }),
    svg("text", { x: pad.l + 4, y: even - 5, "text-anchor": "start", class: "even-label" }, "even spread (1/12 per month)"));
}

function scoreTrend(rows) {
  const W = 720, H = 150, pad = { l: 8, r: 8, t: 22, b: 24 };
  const bw = Math.min(90, (W - pad.l - pad.r) / rows.length);
  const x0 = pad.l + ((W - pad.l - pad.r) - bw * rows.length) / 2;
  const y = (v) => pad.t + (H - pad.t - pad.b) * (1 - v / 100);
  return svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img",
    "aria-label": `Health score by year: ${rows.map((r) => `${r.year} ${r.score}`).join(", ")}` },
    rows.map((r, i) => svg("g", {},
      svg("rect", { x: x0 + i * bw + 10, y: y(r.score), width: bw - 20, height: H - pad.b - y(r.score), rx: 2,
        class: `trend-bar ${scoreClass(r.score)}` }),
      svg("text", { x: x0 + i * bw + bw / 2, y: y(r.score) - 6, "text-anchor": "middle", class: "trend-value" }, r.score),
      svg("text", { x: x0 + i * bw + bw / 2, y: H - 6, "text-anchor": "middle" }, r.year))));
}

async function fillTrend(slot, uid) {
  let data;
  try { data = await api(`/api/municipalities/${encodeURIComponent(uid)}/history`); } catch { return; }
  if (!data.years || data.years.length < 2) return;
  slot.replaceChildren(el("section", { class: "panel chart" },
    el("h2", {}, t("trend.title")),
    el("p", { class: "note" }, t("trend.note")),
    scoreTrend(data.years)));
}

async function renderMunicipality(uid) {
  const m = await api(`/api/municipalities/${encodeURIComponent(uid)}`);
  setTitle(`${muniName(m.name)}, ${m.year}`);
  const trendSlot = el("div");
  const flags = m.flags.length
    ? m.flags.map((f) => el("li", {}, el("strong", {}, flagLabel(f)), ": ", flagDescription(f)))
    : [el("li", { class: "ok" }, t("m.noflags"))];
  view(
    el("a", { class: "crumb", href: "#/" }, t("m.crumb", { year: m.year })),
    el("h1", {}, m.name),
    m.area ? el("p", { class: "lede" }, areaName(m.area)) : null,
    el("a", { class: "button download", href: `/api/municipalities/${encodeURIComponent(m.uid)}/payments.csv?year=${m.year}`,
      download: true }, t("m.download", { n: int.format(m.payments) })),
    el("div", { class: "summary" },
      el("div", { class: "bigscore" },
        el("div", { class: `value ${scoreClass(m.score)}` }, String(m.score)),
        el("div", { class: "label" }, t("m.scoreLabel", { year: m.year }))),
      el("dl", { class: "facts" },
        ...[[t("m.paid"), eur.format(m.total_paid)], [t("m.payments"), int.format(m.payments)],
          [t("m.suppliers"), int.format(m.suppliers)], [t("m.top1"), pct(m.top1_share)],
          [t("m.top5"), pct(m.top5_share)], [t("m.december"), pct(m.december_share)],
          [t("m.unknown"), pct(m.unknown_payee_share)], [t("m.awards"), int.format(m.awards)]]
          .map(([k, v]) => el("div", {}, el("dt", {}, k), el("dd", {}, v))))),
    el("ul", { class: "flaglist" }, flags),
    m.months_with_data < 12
      ? el("p", { class: "coverage" }, t("m.coverage", { n: m.months_with_data }))
      : null,
    trendSlot,
    el("section", { class: "panel chart" },
      el("h2", {}, t("m.monthly")),
      el("p", { class: "note" }, t("m.monthlyNote")),
      monthChart(m.months, m.total_paid)),
    el("div", { class: "grid2" },
      el("section", { class: "panel" },
        el("h2", {}, t("m.topSuppliers")),
        el("p", { class: "note" }, t("m.topSuppliersNote")),
        el("table", {}, el("tbody", {}, m.top_suppliers.map((s) => el("tr", {},
          el("td", {}, el("a", { href: `#/s/${s.afm}` }, s.name || s.afm), el("div", { class: "muted" }, s.afm)),
          el("td", { class: "num" }, eurShort(s.paid)),
          el("td", { class: "num" }, shareCell(s.share))))))),
      el("section", { class: "panel" },
        el("h2", {}, t("m.largest")),
        el("p", { class: "note" }, t("m.largestNote")),
        el("table", {}, el("tbody", {}, m.largest_payments.map((p) => el("tr", {},
          el("td", {},
            // Payee goes to their supplier page; the ΑΔΑ goes to the decision on Diavgeia.
            /^\d{9}$/.test(p.afm || "") ? el("a", { href: `#/s/${p.afm}` }, p.name || p.afm)
              : el("span", {}, p.name || t("m.unidentified")),
            p.subject ? el("div", { class: "subject", title: p.subject }, p.subject) : null,
            el("div", { class: "muted" }, p.date, " · ",
              el("a", { href: diavgeiaUrl(p.ada), target: "_blank", rel: "noopener" }, t("m.ada", { ada: p.ada })))),
          el("td", { class: "num" }, eur.format(p.amount)))))))),
  );
  const awards = awardsPanel(m);
  if (awards) $("#view").append(awards);
  const peers = peersPanel(m);
  if (peers) $("#view").append(peers);
  fillTrend(trendSlot, uid);
}

function peersPanel(m) {
  if (!m.peers || !m.peers.length) return null;
  const row = (p, self) => el("tr", { class: self ? "self" : null },
    el("td", {}, self ? el("strong", {}, muniName(p.name)) : el("a", { href: `#/m/${p.uid}` }, muniName(p.name))),
    el("td", {}, scoreBadge(p.score)),
    el("td", { class: "num" }, eurShort(p.total_paid)),
    el("td", { class: "num hide-sm" }, pct(p.top1_share)),
    el("td", { class: "num hide-sm" }, pct(p.december_share)));
  const all = [...m.peers, { ...m, self: true }].sort((a, b) => a.total_paid - b.total_paid);
  return el("section", { class: "panel" },
    el("h2", {}, t("peers.title")),
    el("p", { class: "note" },
      m.size_band ? t(`peers.band.${m.size_band}`, { name: muniName(m.name) }) : "",
      t("peers.note")),
    el("table", {},
      el("thead", {}, el("tr", {}, el("th", {}, t("col.municipality")), el("th", {}, t("col.score")),
        el("th", { class: "num" }, t("col.paid")), el("th", { class: "num hide-sm" }, t("col.top")),
        el("th", { class: "num hide-sm" }, t("col.december")))),
      el("tbody", {}, all.map((p) => row(p, p.self)))));
}

function awardsPanel(m) {
  if (!m.awards) return null;
  const rows = (m.top_contractors || []).map((c) => el("tr", {},
    el("td", {}, el("a", { href: `#/s/${c.afm}` }, c.name || c.afm), el("div", { class: "muted" }, c.afm)),
    el("td", { class: "num" }, t(c.awards === 1 ? "aw.count.one" : "aw.count.many", { n: int.format(c.awards) })),
    el("td", { class: "num" }, eurShort(c.awarded)),
    el("td", { class: "num" }, shareCell(c.share))));
  return el("section", { class: "panel" },
    el("h2", {}, t("aw.title")),
    el("p", { class: "note" },
      t("aw.summary", { n: int.format(m.awards), amount: eur.format(m.awarded), year: m.year }),
      t("aw.top", { share: pct(m.award_top1_share) })),
    rows.length ? el("table", {}, el("tbody", {}, rows)) : null);
}

// ---------------------------------------------------------------- supplier

function activityLine(a) {
  if (!a || !a.first_payment) return null;
  const date = (d) => new Intl.DateTimeFormat(locale(), { dateStyle: "medium" }).format(new Date(`${d}T12:00:00`));
  return el("p", { class: "activity" }, a.first_payment === a.last_payment
    ? t("s.activity.once", { date: date(a.first_payment) })
    : t(a.years === 1 ? "s.activity.one" : "s.activity.many",
      { first: date(a.first_payment), last: date(a.last_payment), n: a.years }));
}

async function renderSupplier(afm) {
  const s = await api(`/api/suppliers/${encodeURIComponent(afm)}`);
  setTitle(s.name || afm);
  const n = s.municipalities.length;
  const paidText = n
    ? t(n === 1 ? "s.paid.one" : "s.paid.many", { amount: eur.format(s.total_paid), n, year: s.year })
    : t("s.nopay", { year: s.year });
  const awardText = s.awards && s.awards.length ? t("s.awarded", { amount: eur.format(s.total_awarded) }) : "";
  view(
    el("a", { class: "crumb", href: "#/suppliers" }, t("s.crumb", { year: s.year })),
    el("h1", {}, s.name || afm),
    el("p", { class: "lede" }, t("s.taxid", { afm }), paidText, awardText),
    activityLine(s.activity),
    n ? el("section", { class: "panel" },
      el("h2", {}, t("s.who")),
      el("p", { class: "note" }, t("s.whoNote")),
      el("table", {}, el("tbody", {}, s.municipalities.map((m) => el("tr", {},
        el("td", {}, el("a", { href: `#/m/${m.uid}` }, muniName(m.municipality))),
        el("td", { class: "num" }, t("s.payments", { n: int.format(m.payments) })),
        el("td", { class: "num" }, eur.format(m.paid)),
        el("td", { class: "num" }, shareCell(m.share))))))) : null,
    s.total_paid ? el("section", { class: "panel chart" },
      el("h2", {}, t("s.monthly")),
      el("p", { class: "note" }, t("s.monthlyNote")),
      monthChart(Array.from({ length: 12 }, (_, i) =>
        (s.months || []).find((x) => x.month === i + 1) || { month: i + 1, paid: 0, payments: 0 }), s.total_paid)) : null,
    s.awards && s.awards.length ? el("section", { class: "panel" },
      el("h2", {}, t("s.awards")),
      el("table", {}, el("tbody", {}, s.awards.map((a) => el("tr", {},
        el("td", {}, el("a", { href: `#/m/${a.uid}` }, muniName(a.municipality))),
        el("td", { class: "num" }, `${int.format(a.awards)} ${a.awards === 1 ? "award" : "awards"}`),
        el("td", { class: "num" }, eur.format(a.awarded))))))) : null,
    s.recent_payments.length ? el("section", { class: "panel" },
      el("h2", {}, t("s.recent")),
      el("table", {}, el("tbody", {}, s.recent_payments.map((p) => el("tr", {},
        el("td", {}, el("a", { href: diavgeiaUrl(p.ada), target: "_blank", rel: "noopener" }, p.date)),
        el("td", {}, muniName(p.municipality)),
        el("td", { class: "muted hide-sm" }, (p.subject || "").slice(0, 90)),
        el("td", { class: "num" }, eur.format(p.amount))))))) : null,
  );
}

async function renderSuppliers() {
  const data = await api("/api/suppliers");
  setTitle(t("sl.title", { year: data.year }));
  view(
    el("h1", {}, t("sl.title", { year: data.year })),
    el("p", { class: "lede" }, t("sl.lede")),
    el("table", {},
      el("thead", {}, el("tr", {}, el("th", {}, t("sl.supplier")), el("th", { class: "num" }, t("sl.paid")),
        el("th", { class: "num hide-sm" }, t("sl.payments")), el("th", { class: "num" }, t("sl.munis")))),
      el("tbody", {}, data.suppliers.map((s) => el("tr", { class: "link", onclick: () => { location.hash = `#/s/${s.afm}`; } },
        el("td", {}, el("a", { href: `#/s/${s.afm}` }, s.name || s.afm), el("div", { class: "muted" }, s.afm)),
        el("td", { class: "num" }, eurShort(s.paid)),
        el("td", { class: "num hide-sm" }, int.format(s.payments)),
        el("td", { class: "num" }, int.format(s.municipalities)))))));
}

// ---------------------------------------------------------------- search

function initSearch() {
  const input = $("#search"), box = $("#search-results");
  let timer = null;
  const close = () => { box.hidden = true; };
  input.addEventListener("input", () => {
    clearTimeout(timer);
    const q = input.value.trim();
    if (q.length < 2) { close(); return; }
    timer = setTimeout(async () => {
      let r;
      try { r = await api(`/api/search?q=${encodeURIComponent(q)}`); } catch { close(); return; }
      const items = [];
      if (r.municipalities.length) {
        items.push(el("h3", {}, t("search.munis")),
          ...r.municipalities.map((m) => el("a", { href: `#/m/${m.uid}`, onclick: close }, muniName(m.name))));
      }
      if (r.suppliers.length) {
        items.push(el("h3", {}, t("search.suppliers")),
          ...r.suppliers.map((s) => el("a", { href: `#/s/${s.afm}`, onclick: close }, s.name || s.afm,
            el("span", { class: "sub" }, t(s.municipalities === 1 ? "search.sub.one" : "search.sub.many",
              { afm: s.afm, amount: eurShort(s.paid), n: s.municipalities })))));
      }
      box.replaceChildren(...(items.length ? items : [el("div", { class: "none" }, t("search.none"))]));
      box.hidden = false;
    }, 200);
  });
  input.addEventListener("keydown", (e) => { if (e.key === "Escape") close(); });
  document.addEventListener("click", (e) => { if (!e.target.closest(".search")) close(); });
}

// ---------------------------------------------------------------- routing

async function route() {
  $("#search-results").hidden = true;
  // The map is kept between pages; don't let a tooltip from the last visit reappear with it.
  if (mapState.popup) mapState.popup.remove();
  const [path, query = ""] = (location.hash || "#/").split("?");
  const [, kind, id] = path.split("/");
  const params = new URLSearchParams(query);
  if (!kind) {
    state.area = params.get("area") || "";
    state.flag = FLAG_KEYS.includes(params.get("flag")) ? params.get("flag") : "";
  }
  const section = kind === "suppliers" || kind === "s" ? "#/suppliers" : "#/";
  document.querySelectorAll(".nav a").forEach((a) =>
    a.setAttribute("aria-current", a.getAttribute("href") === section ? "page" : "false"));
  // Only show a loading message if the page takes noticeably long, to avoid flicker.
  const slow = setTimeout(() => view(el("p", { class: "loading", role: "status" }, t("loading"))), 300);
  try {
    if (kind === "m" && id) await renderMunicipality(decodeURIComponent(id));
    else if (kind === "s" && id) await renderSupplier(decodeURIComponent(id));
    else if (kind === "suppliers") await renderSuppliers();
    else if (!kind) await renderRanking();
    else renderNotFound();
  } catch (err) {
    showError(err);
  } finally {
    clearTimeout(slow);
  }
}

function showLastRun() {
  if (!state.lastRun || Number.isNaN(state.lastRun.getTime())) return;
  const when = new Intl.DateTimeFormat(locale(), { dateStyle: "long", timeStyle: "short" }).format(state.lastRun);
  $("#last-run").textContent = t("foot.lastrun", { when });
}

function setLang(next) {
  lang = next;
  try { localStorage.setItem("elenchos.lang", lang); } catch { /* private mode: keep for this visit only */ }
  $("#lang").textContent = lang === "el" ? "EN" : "ΕΛ";
  applyStaticText();
  showLastRun();
  route();
}

async function start() {
  applyStaticText();
  $("#lang").textContent = lang === "el" ? "EN" : "ΕΛ";
  $("#lang").addEventListener("click", () => setLang(lang === "el" ? "en" : "el"));
  $("#method-link").addEventListener("click", (e) => { e.preventDefault(); $("#method").showModal(); });
  initSearch();
  try {
    const meta = await (await fetch("/api/meta")).json();
    if (meta.years) {
      state.years = meta.years;
      state.year = meta.years[0];
      state.flags = meta.flags || {};
      state.areas = meta.areas || [];
      const sel = $("#year");
      sel.replaceChildren(...meta.years.map((y) => el("option", { value: y }, y)));
      sel.addEventListener("change", () => { state.year = Number(sel.value); route(); });
      // Postgres sends "2026-12-21 08:02:00+00"; make it ISO 8601 so every browser parses it.
      const iso = meta.last_run && meta.last_run.finished_at
        ? meta.last_run.finished_at.replace(" ", "T").replace(/([+-]\d{2})$/, "$1:00") : null;
      state.lastRun = iso ? new Date(iso) : null;
      showLastRun();
    } else {
      $("#year").hidden = true;
    }
  } catch { /* route() shows the error state */ }
  window.addEventListener("hashchange", () => route().then(focusView));
  // The skip link would otherwise change the address to #view, which the router reads as the ranking.
  $(".skip").addEventListener("click", (e) => { e.preventDefault(); focusView(); $("#view").scrollIntoView(); });
  route();
}

start();
