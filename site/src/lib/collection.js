import { copyFor, validatePublishedObject } from './exhibitions.js';
import { withBase } from './base.js';
import worldPairings from '../data/world-pairings.json';
import { worldFor } from '../data/worlds.js';

function slugify(value) {
  return String(value)
    .normalize('NFKD')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
}

export function objectKey(object) {
  return `${object.source}:${object.source_id}`;
}

export function objectSlug(object) {
  return slugify(`${object.source}-${object.source_id}`);
}

export function objectPath(object) {
  return withBase(`/objects/${objectSlug(object)}/`);
}

export function textSlug(ref) {
  return slugify(ref);
}

export function textPath(ref) {
  return withBase(`/texts/${textSlug(ref)}/`);
}

// World pairings are compiled by `pipeline world-build` from editorial
// decisions; this module only turns them into public records. One object
// record per unique object key (an object serving two passages stays ONE
// record listing both), one text record per unique passage ref.
function compiledWorldPairings() {
  return Object.values(worldPairings).flatMap((world) =>
    (world.pairings ?? []).map((pairing) => ({ pairing, world })));
}

function worldMetaFor(slug) {
  const known = worldFor(slug);
  return {
    title: known?.title ?? slug,
    shortTitle: known?.shortTitle ?? slug,
    tag: `${(known?.shortTitle ?? slug).replace(/^The /, '')} world`,
  };
}

function buildWorldObjectRecords(entries) {
  const records = new Map();

  for (const { pairing, world } of entries) {
    const object = pairing.object;
    const meta = worldMetaFor(world.world);
    validatePublishedObject(
      { ...object, rights: object.rights_url },
      world.publication_mode ?? 'noncommercial',
    );
    const key = objectKey(object);
    if (!records.has(key)) {
      records.set(key, {
        ...object,
        rights: object.rights_url ?? '',
        key,
        slug: objectSlug(object),
        exhibitions: [],
        passages: [],
        pairings: [],
        worlds: [],
        provenance: 'world-pairing',
      });
    }

    const record = records.get(key);
    if (!record.passages.some((item) => item.ref === pairing.passage.ref)) {
      record.passages.push({ ...pairing.passage });
    }
    record.pairings.push({
      id: pairing.id,
      family: pairing.family,
      link_type: pairing.link_type,
      assertion: pairing.assertion,
      lexeme: pairing.lexeme,
      citations: pairing.citations ?? [],
    });
    if (!record.worlds.some((item) => item.slug === world.world)) {
      record.worlds.push({
        slug: world.world,
        title: meta.title,
        shortTitle: meta.shortTitle,
        tag: meta.tag,
        anchor: '#approved-heading',
      });
    }
  }

  for (const record of records.values()) {
    record.link_type = record.pairings.some((item) => item.link_type === 'contextual')
      ? 'contextual'
      : 'parallel';
    record.assertions = record.pairings.map((item) => item.assertion);
    record.assertion = record.assertions.join(' ');
    const seenCitations = new Set();
    record.citations = record.pairings
      .filter((item) => item.link_type === 'contextual')
      .flatMap((item) => item.citations)
      .filter((citation) => {
        if (seenCitations.has(citation.citation)) return false;
        seenCitations.add(citation.citation);
        return true;
      });
    record.lexemes = [...new Set(record.pairings.map((item) => item.lexeme))];
  }

  return records;
}

function buildWorldTextRecords(entries) {
  const records = new Map();

  for (const { pairing, world } of entries) {
    const passage = pairing.passage;
    const meta = worldMetaFor(world.world);
    if (!records.has(passage.ref)) {
      records.set(passage.ref, {
        ...passage,
        slug: textSlug(passage.ref),
        exhibitions: [],
        objects: [],
        pairings: [],
        worlds: [],
        provenance: 'world-pairing',
      });
    }

    const record = records.get(passage.ref);
    if (!record.objects.some((item) => objectKey(item) === objectKey(pairing.object))) {
      record.objects.push({ ...pairing.object, rights: pairing.object.rights_url ?? '' });
    }
    record.pairings.push({
      id: pairing.id,
      family: pairing.family,
      link_type: pairing.link_type,
      assertion: pairing.assertion,
      lexeme: pairing.lexeme,
      citations: pairing.citations ?? [],
    });
    if (!record.worlds.some((item) => item.slug === world.world)) {
      record.worlds.push({
        slug: world.world,
        title: meta.title,
        shortTitle: meta.shortTitle,
        tag: meta.tag,
        anchor: '#approved-heading',
      });
    }
  }

  for (const record of records.values()) {
    record.link_type = record.pairings.some((item) => item.link_type === 'contextual')
      ? 'contextual'
      : 'parallel';
    record.assertions = record.pairings.map((item) => item.assertion);
    record.lexemes = [...new Set(record.pairings.map((item) => item.lexeme))];
  }

  return records;
}

// A world-pairing slug colliding with a concept-derived one would silently
// overwrite a public URL. Different sources should never collide — so fail
// loudly at build time rather than overwrite.
function mergeRecords(baseRecords, worldRecords, kind) {
  const merged = new Map();
  for (const record of baseRecords) {
    merged.set(record.slug, record);
  }
  for (const [key, record] of worldRecords) {
    if (merged.has(record.slug)) {
      throw new Error(`World-pairing ${kind} slug "${record.slug}" (${key}) collides with an existing concept-derived ${kind} record — refusing to overwrite`);
    }
    merged.set(record.slug, record);
  }
  return [...merged.values()];
}

export function buildObjectRecords(data) {
  const records = new Map();

  for (const concept of data.concepts) {
    for (const object of concept.objects) {
      validatePublishedObject(object, data.publication_mode ?? 'noncommercial');
      const key = objectKey(object);
      if (!records.has(key)) {
        records.set(key, {
          ...object,
          key,
          slug: objectSlug(object),
          exhibitions: [],
          passages: [],
        });
      }

      const record = records.get(key);
      record.exhibitions.push({
        slug: concept.slug,
        display_en: concept.display_en,
        display_he: concept.display_he,
        copy: copyFor(concept),
      });
      for (const passage of concept.passages) {
        if (!record.passages.some((item) => item.ref === passage.ref)) {
          record.passages.push(passage);
        }
      }
    }
  }

  return mergeRecords([...records.values()], buildWorldObjectRecords(compiledWorldPairings()), 'object');
}

export function buildTextRecords(data) {
  const records = new Map();

  for (const concept of data.concepts) {
    for (const passage of concept.passages) {
      if (!records.has(passage.ref)) {
        records.set(passage.ref, {
          ...passage,
          slug: textSlug(passage.ref),
          exhibitions: [],
          objects: [],
        });
      }

      const record = records.get(passage.ref);
      if (!record.exhibitions.some((item) => item.slug === concept.slug)) {
        record.exhibitions.push({
          slug: concept.slug,
          display_en: concept.display_en,
          display_he: concept.display_he,
          copy: copyFor(concept),
        });
      }
      for (const object of concept.objects) {
        if (!record.objects.some((item) => objectKey(item) === objectKey(object))) {
          record.objects.push(object);
        }
      }
    }
  }

  return mergeRecords([...records.values()], buildWorldTextRecords(compiledWorldPairings()), 'text');
}
