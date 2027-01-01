import skill from "../skills/tharb/SKILL.md";
import acceptable from "../skills/tharb/references/acceptable-arabic.md";
import ui from "../skills/tharb/references/ui-microcopy.md";
import prose from "../skills/tharb/references/long-form.md";
import voice from "../skills/tharb/references/voice.md";
import { makeGuide } from "./guide.mjs";
import { unavailable } from "./http.mjs";
import { review } from "./review.mjs";
export { ReviewQuota } from "./quota.mjs";

const guide = makeGuide({ skill, acceptable, ui, prose, voice });

export default {
  async fetch(request, env) {
    try {
      return await review(request, env, guide);
    } catch {
      // Never return provider errors, prompts or credentials to the browser.
      return unavailable();
    }
  },
};
