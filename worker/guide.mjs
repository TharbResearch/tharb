// The preview reads files and Wrangler bundles them. Both supply the same references.
export function makeGuide({ skill, acceptable, ui, prose, voice }) {
  const instructions = skill + "\n" + acceptable;
  const reference = { ui, technical: prose, editorial: prose + "\n" + voice, marketing: prose };
  return (scope) => instructions + "\n" + reference[scope];
}
