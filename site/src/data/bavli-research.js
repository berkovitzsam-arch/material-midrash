import inventory from '../../../data/worlds/babylonian-talmud-inventory.json';
import review from '../../../data/worlds/babylonian-talmud-review.json';
import lexicalInventory from '../../../data/worlds/babylonian-talmud-lexical-inventory.json';
import pilot from '../../../data/worlds/babylonian-talmud-pilot.json';
import worldPairings from './world-pairings.json';

const objectByKey = new Map();
for (const object of inventory.objects) {
  objectByKey.set(object.key, object);
  for (const memberKey of object.member_keys ?? []) objectByKey.set(memberKey, object);
}

function sefariaUrl(ref) {
  return `https://www.sefaria.org/${ref.replaceAll(' ', '_')}`;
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
    sources: decision.sources ?? [],
    scores: decision.scores,
  };
}

export const bavliResearch = {
  generatedAt: inventory.generated_at,
  reviewedAt: review.reviewed_at,
  // Compiled by `pipeline world-build` from editorial_decision == "approved"
  // decisions only. This file adds no pairing of its own.
  approvedPairings: (worldPairings['babylonian-talmud']?.pairings ?? []).map((pairing) => ({
    id: pairing.id,
    family: pairing.family,
    linkType: pairing.link_type,
    assertion: pairing.assertion,
    lexeme: pairing.lexeme,
    citations: pairing.citations,
    object: {
      key: pairing.object.key,
      source: pairing.object.source,
      sourceId: pairing.object.source_id,
      accessionNumber: pairing.object.accession_number,
      title: pairing.object.title,
      dateDisplay: pairing.object.date_display,
      medium: pairing.object.medium,
      imageUrl: pairing.object.image_url,
      pageUrl: pairing.object.page_url,
      creditLine: pairing.object.credit_line,
      rightsLabel: pairing.object.rights_label,
      rightsUrl: pairing.object.rights_url,
      placeScope: pairing.object.place_scope,
      place: pairing.object.place,
    },
    passage: pairing.passage,
  })),
  approvedDecision: worldPairings['babylonian-talmud']
    ? {
        decidedAt: worldPairings['babylonian-talmud'].decided_at,
        decidedBy: worldPairings['babylonian-talmud'].decided_by,
        summary: worldPairings['babylonian-talmud'].summary,
      }
    : null,
  inventory: {
    stats: inventory.stats,
    families: inventory.families,
  },
  lexical: {
    generatedAt: lexicalInventory.generated_at,
    tally: lexicalInventory.tally,
    headline: lexicalInventory.cross_reference_to_object_inventory.headline,
    priorities: [
      'architecture-built-environment',
      'amulets-ritual',
      'food-storage-vessels',
      'seals-writing',
      'lighting',
      'games-play',
    ].map((slug) => lexicalInventory.cross_reference_to_object_inventory.families
      .find((family) => family.object_family === slug)),
  },
  // The review adjudicated the v1 queue, which has since been superseded. The
  // page must never let the completed 108 read as a verdict on what discovery
  // currently proposes, so both are derived here and stated separately.
  currentQueue: {
    candidates: pilot.stats.pairing_candidates,
    families: pilot.stats.families,
    objects: pilot.stats.catalog_objects,
    placeScopes: pilot.stats.place_scopes ?? {},
    generatedAt: pilot.generated_at,
  },
  review: {
    coverage: review.coverage,
    revisionNote: review.revision_note,
    questions: review.decisions
      .filter((decision) => decision.decision === 'shortlist')
      .map(researchLead),
    holds: review.decisions
      .filter((decision) => decision.decision === 'hold')
      .map(researchLead),
  },
};
