export const timeline = {
  title: "The Rise of King Arthur",
  fps: 24,

  scenes: [
    {
      id: "scene_01",
      start: 0,
      end: 6,
      visual: "introduction",
      narration: "narrator_01",
      description: "Introduce King Arthur in the early Middle Ages.",
      music: "medieval_ambient",
      soundEffects: []
    },
    {
      id: "scene_02",
      start: 6,
      end: 11,
      visual: "character_dialogue",
      dialogue: "character_01",
      speaker: "character_01",
      description: "The character declares his determination to defend the kingdom.",
      music: "dramatic_tension",
      soundEffects: []
    },
    {
      id: "scene_03",
      start: 11,
      end: 20,
      visual: "battle",
      narration: "narrator_02",
      description: "Thousands of soldiers march toward the battlefield.",
      music: "epic_battle",
      soundEffects: ["battle_ambience"]
    }
  ]
};

export const DUR = 20;
