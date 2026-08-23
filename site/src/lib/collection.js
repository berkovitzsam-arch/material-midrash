import { copyFor, validatePublishedObject } from './exhibitions.js';
import { withBase } from './base.js';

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

  return [...records.values()];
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

  return [...records.values()];
}
