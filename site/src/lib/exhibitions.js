export const featuredSlug = 'oil-lamp';

export const exhibitionCopy = {
  'oil-lamp': {
    number: '01',
    title: 'What kind of lamp did the Mishnah mean?',
    shortTitle: 'The lamp the Mishnah imagined',
    deck: 'A first-century glass vessel, a rabbinic argument about wicks, and the material world between them.',
    eyebrow: 'Light, law, and ordinary objects',
    transition: 'The argument is technical because the object was ordinary. Oil, wick, vessel, flame: a small domestic technology becomes the boundary of Shabbat.',
  },
  menorah: {
    number: '02',
    title: 'A lampstand after the Temple',
    shortTitle: 'The menorah after the Temple',
    deck: 'A biblical design, a Roman lampstand, and a menorah scratched into glass centuries after the sanctuary was gone.',
    eyebrow: 'Memory carried in an image',
    transition: 'The text specifies an object. History turns that object into a memory, a symbol, and a claim about continuity.',
  },
  'incense-altar': {
    number: '03',
    title: 'The shape of sacred smoke',
    shortTitle: 'The shape of sacred smoke',
    deck: 'Exodus describes an altar. Objects from neighboring cultures show how incense occupied the ancient Mediterranean world.',
    eyebrow: 'Ritual beyond the page',
    transition: 'These objects do not reconstruct the biblical altar. They place incense inside a wider world of scent, offering, and sacred space.',
  },
  shofar: {
    number: '04',
    title: 'A sound preserved as an object',
    shortTitle: 'A sound preserved',
    deck: 'The Torah commands a blast; the Mishnah debates the horn; museums preserve the instruments that carried the sound.',
    eyebrow: 'Ritual, migration, survival',
    transition: 'A shofar is both durable and incomplete in a museum case. Its purpose is sound, breath, and assembly—everything the display cannot contain.',
  },
  'tree-of-life': {
    number: '05',
    title: 'Before Eden had a picture',
    shortTitle: 'Before Eden had a picture',
    deck: 'Genesis names a tree of life. An older sacred-tree image from Nimrud opens the motif into the visual world around the text.',
    eyebrow: 'A motif older than its telling',
    transition: 'A visual parallel is not a source. It is a way to see that sacred trees already carried meaning across the ancient Near East.',
  },
  creation: {
    number: '06',
    title: 'How creation entered the page',
    shortTitle: 'Creation inside a letter',
    deck: 'A single verse becomes an entire painted cosmos in a medieval manuscript.',
    eyebrow: 'Text becoming image',
    transition: 'The manuscript does not illustrate a neutral scene. It shows what happens when a community reads creation through its own theology and visual language.',
  },
};

export function copyFor(concept) {
  return exhibitionCopy[concept.slug] ?? {
    number: '—',
    title: concept.display_en,
    shortTitle: concept.display_en,
    deck: `Jewish texts and the surviving objects that bring ${concept.display_en.toLowerCase()} into view.`,
    eyebrow: 'A material reading',
    transition: 'The object and the passage meet here as a carefully labelled comparison, not as proof of a historical connection.',
  };
}

export function sefariaUrl(ref) {
  return `https://www.sefaria.org/${String(ref).trim().replaceAll(' ', '_')}`;
}

export function sourceName(source) {
  return ({
    met: 'The Metropolitan Museum of Art',
    cleveland: 'Cleveland Museum of Art',
    aic: 'Art Institute of Chicago',
    europeana: 'Europeana',
    'british-museum': 'The British Museum',
  })[source] ?? source;
}

export function rightsName(rights) {
  if (rights?.includes('/zero/')) return 'CC0 1.0';
  if (rights?.includes('publicdomain/mark')) return 'Public Domain Mark 1.0';
  if (rights?.includes('/by-nc-sa/')) return 'CC BY-NC-SA 4.0';
  if (rights?.includes('/by-nc/')) return 'CC BY-NC 4.0';
  if (rights?.includes('/by-sa/')) return 'CC BY-SA 4.0';
  if (rights?.includes('/by/')) return 'CC BY 4.0';
  return 'Rights not cleared for publication';
}

export function rightsTier(rights) {
  if (rights?.includes('/zero/') || rights?.includes('publicdomain/mark')) return 'public-domain';
  if (rights?.includes('/by-nc')) return 'noncommercial';
  if (rights?.includes('/by')) return 'attribution';
  return 'research-only';
}

export function rightsUrl(rights) {
  return /^https:\/\/creativecommons\.org\/(publicdomain|licenses)\//.test(rights ?? '')
    ? rights
    : '';
}

export function validatePublishedObject(object, publicationMode = 'noncommercial') {
  const tier = rightsTier(object.rights);
  const modeAllows = tier === 'public-domain'
    || (tier === 'attribution' && ['commercial', 'noncommercial'].includes(publicationMode))
    || (tier === 'noncommercial' && publicationMode === 'noncommercial');
  if (!modeAllows) {
    throw new Error(`${object.source}:${object.source_id} rights are incompatible with ${publicationMode}`);
  }
  if (['attribution', 'noncommercial'].includes(tier)) {
    if (!object.credit_line) throw new Error(`${object.source}:${object.source_id} is missing image credit`);
    if (!object.page_url) throw new Error(`${object.source}:${object.source_id} is missing museum record URL`);
  }
}

export function layerName(layer) {
  return ({
    'biblical-world': 'Biblical world',
    'ritual-object': 'Ritual life',
    'jewish-life': 'Jewish life',
    'fine-art': 'Artistic afterlife',
  })[layer] ?? layer.replaceAll('-', ' ');
}
