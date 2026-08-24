import inventory from '../../../data/worlds/rambam-inventory.json';
import review from '../../../data/worlds/rambam-review.json';
import pilot from '../../../data/worlds/rambam-pilot.json';

// The Rambam world has no lexical-inventory JSON and no editorial-decision
// layer yet (see rambam-review-report.md §9), so this module derives only from
// inventory + pilot + review. It adds no pairing and approves nothing.

const objectByKey = new Map();
for (const object of inventory.objects) {
  objectByKey.set(object.key, object);
  for (const memberKey of object.member_keys ?? []) objectByKey.set(memberKey, object);
}

function sefariaUrl(ref) {
  return `https://www.sefaria.org/${ref.replaceAll(' ', '_')}`;
}

// Review sources here are recorded as prose strings, not objects. Extract a
// resolvable DOI link when one is present; otherwise render citation text only.
function sourceEntry(text) {
  const doi = text.match(/10\.\d{4,9}\/[^\s,;)]+/);
  return {
    citation: text,
    url: doi ? `https://doi.org/${doi[0].replace(/[.)]+$/, '')}` : null,
  };
}

function researchLead(decision) {
  const object = objectByKey.get(decision.object_key);
  return {
    id: decision.candidate_id,
    decision: decision.decision,
    family: decision.family,
    object: object ? {
      key: object.key,
      title: object.title,
      imageUrl: object.image_url,
      pageUrl: object.page_url,
      date: object.date_display,
      medium: object.medium,
      rights: object.rights,
      rightsTier: object.rights_tier,
      creditLine: object.credit_line,
      placeScope: object.place.scope,
      place: object.place.evidence,
    } : {
      key: decision.object_key,
      title: decision.object_key,
      imageUrl: '',
      pageUrl: '',
      date: '',
      medium: '',
      rights: '',
      rightsTier: 'research-only',
      creditLine: '',
      placeScope: 'unknown',
      place: 'Object metadata unavailable in the inventory',
    },
    textRef: decision.text_ref,
    textUrl: sefariaUrl(decision.text_ref),
    lexeme: decision.lexeme,
    linkType: decision.suggested_link_type,
    reason: decision.reason,
    workingAssertion: decision.suggested_assertion,
    unresolved: decision.unresolved ?? [],
    sources: (decision.sources ?? []).map(sourceEntry),
  };
}

export const rambamResearch = {
  generatedAt: inventory.generated_at,
  reviewedAt: review.reviewed_at,
  // No approved pairings exist for this world. The field stays null so any
  // future component fails loud rather than silently rendering an empty set.
  approvedPairings: [],
  approvedDecision: null,
  inventory: {
    stats: inventory.stats,
    families: inventory.families,
  },
  currentQueue: {
    candidates: pilot.stats.pairing_candidates,
    families: pilot.stats.families,
    objects: pilot.stats.catalog_objects,
    distinctRefs: review.queue_reviewed.match(/(\d+) distinct refs/)?.[1] ?? null,
    placeScopes: pilot.stats.place_scopes ?? {},
    generatedAt: pilot.generated_at,
  },
  // Families the queue configured lexemes for but where the census holds zero
  // objects — the honest acquisition-gap list, derived not narrated.
  emptyFamilies: pilot.families
    .filter((family) => (family.objects ?? []).length === 0)
    .map((family) => ({
      slug: family.slug,
      display: family.display,
      lexemes: (family.lexemes ?? []).map((lexeme) => ({
        term: lexeme.term,
        gloss: lexeme.gloss,
      })),
    })),
  review: {
    coverage: review.coverage,
    questions: review.decisions
      .filter((decision) => decision.decision === 'shortlist')
      .map(researchLead),
    holds: review.decisions
      .filter((decision) => decision.decision === 'hold')
      .map(researchLead),
  },
};
