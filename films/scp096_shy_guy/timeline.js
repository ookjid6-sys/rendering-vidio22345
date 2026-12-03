(function () {
  const DURATION = 40;

  function lerp(a, b, t) {
    return a + (b - a) * Math.max(0, Math.min(1, t));
  }

  window.TL = {
    dur: DURATION,
    theme: 'horror',
    ev: [],
    lines: [
      { id: 'l1', who: 'RESEARCHER', t: 1.0, max: 7.0, text: 'Look closely at the background of this photograph...' },
      { id: 'l2', who: 'RESEARCHER', t: 15.5, max: 23.5, text: 'Why is it trembling... do not look at its face!' },
      { id: 'l3', who: 'CONTAINMENT ALERT', t: 24.5, max: 32.5, text: 'Containment breach! All personnel evacuate immediately!' }
    ],
    getState: function (t) {
      const ct = Math.max(0, Math.min(DURATION, Number(t) || 0));

      // Scene 1: The Photograph (0-7s)
      if (ct < 7) {
        const p = ct / 7;
        return {
          badge: 'SCENE 1 · THE PHOTOGRAPH',
          speaker: 'SITE RESEARCH LOG',
          subtitle: 'A researcher examines a photograph in the dark containment facility... a pale figure stands far behind.',
          resX: lerp(-1.3, -1.15, p),
          resZ: lerp(3.1, 2.95, p),
          resYaw: lerp(0.22, 0.35, p),
          resWalk: 0.0,
          scpX: 2.4,
          scpZ: -4.2,
          scpYaw: -0.5,
          scpTremor: 0.0,
          faceCover: 1.0,
          jawOpen: 0.05,
          breachFactor: 0.0,
          blackout: 0.0,
          camPos: [lerp(-0.35, -0.78, p), lerp(2.25, 1.72, p), lerp(4.6, 2.75, p)],
          camLook: [-0.9, 1.16, 1.85]
        };
      }

      // Scene 2: The Discovery (7-15s)
      if (ct < 15) {
        const p = (ct - 7) / 8;
        return {
          badge: 'SCENE 2 · THE DISCOVERY',
          speaker: 'CONTAINMENT CHAMBER',
          subtitle: 'SCP-096 sits motionless in the corner, covering its face with elongated pale hands.',
          resX: lerp(-1.15, -0.65, p),
          resZ: lerp(2.95, 2.2, p),
          resYaw: lerp(0.35, 0.52, p),
          resWalk: 0.35,
          scpX: lerp(2.4, 2.1, p),
          scpZ: lerp(-4.2, -3.6, p),
          scpYaw: lerp(-0.5, -0.68, p),
          scpTremor: lerp(0.05, 0.22, p),
          faceCover: lerp(1.0, 0.92, p),
          jawOpen: lerp(0.05, 0.14, p),
          breachFactor: lerp(0.0, 0.15, p),
          blackout: 0.0,
          camPos: [lerp(0.2, 0.85, p), lerp(2.1, 2.25, p), lerp(3.2, 1.4, p)],
          camLook: [lerp(0.5, 1.8, p), 1.95, -3.5]
        };
      }

      // Scene 3: The Reaction (15-24s)
      if (ct < 24) {
        const p = (ct - 15) / 9;
        return {
          badge: 'SCENE 3 · THE REACTION',
          speaker: 'SCP-096 · DISTRESS',
          subtitle: 'Trembling escalates as its hands pull away from its face, exposing a horrifying jaw.',
          resX: lerp(-0.65, -1.2, p),
          resZ: lerp(2.2, 2.8, p),
          resYaw: lerp(0.52, 0.85, p),
          resWalk: 0.55,
          scpX: lerp(2.1, 1.4, p),
          scpZ: lerp(-3.6, -1.8, p),
          scpYaw: lerp(-0.68, -0.35, p),
          scpTremor: lerp(0.25, 1.0, p),
          faceCover: lerp(0.92, 0.05, Math.min(1, p * 1.25)),
          jawOpen: lerp(0.15, 1.0, p),
          breachFactor: lerp(0.15, 0.55, p),
          blackout: 0.0,
          camPos: [lerp(1.1, 1.25, p), lerp(2.3, 2.55, p), lerp(0.8, -0.15, p)],
          camLook: [1.4, 2.45, -1.75]
        };
      }

      // Scene 4: Containment Failure (24-33s)
      if (ct < 33) {
        const p = (ct - 24) / 9;
        return {
          badge: 'SCENE 4 · CONTAINMENT FAILURE',
          speaker: 'SITE ALARM',
          subtitle: 'Red emergency lights flash across the corridor as researchers retreat in chaos.',
          resX: lerp(-1.2, -3.4, p),
          resZ: lerp(2.8, 6.2, p),
          resYaw: Math.PI + 0.2,
          resWalk: 1.0,
          scpX: lerp(1.4, -0.4, p),
          scpZ: lerp(-1.8, 2.6, p),
          scpYaw: lerp(-0.35, 0.15, p),
          scpTremor: 1.0,
          faceCover: 0.0,
          jawOpen: 1.0,
          breachFactor: lerp(0.55, 1.0, p),
          blackout: 0.0,
          camPos: [
            lerp(-0.8, 0.6, p) + Math.sin(ct * 18) * 0.12,
            lerp(2.4, 2.15, p),
            lerp(5.8, 4.4, p)
          ],
          camLook: [0, 2.0, 0.5]
        };
      }

      // Scene 5: The Final Encounter (33-40s) -> Cut to black
      const p = (ct - 33) / 7;
      const cutToBlack = p > 0.84 ? (p - 0.84) / 0.16 : 0;
      return {
        badge: 'SCENE 5 · THE FINAL ENCOUNTER',
        speaker: 'CORRIDOR · END OF LOG',
        subtitle: 'The corridor falls silent... a pale silhouette emerges from the dark.',
        resX: -4.2,
        resZ: 7.0,
        resYaw: Math.PI,
        resWalk: 0.0,
        scpX: lerp(0.35, 0.0, p),
        scpZ: lerp(-16.5, -5.5, p),
        scpYaw: 0.0,
        scpTremor: lerp(0.4, 0.85, p),
        faceCover: 0.0,
        jawOpen: 0.9,
        breachFactor: lerp(0.85, 1.0, p),
        blackout: Math.max(0, Math.min(1, cutToBlack)),
        camPos: [lerp(-1.2, 0.15, p), lerp(1.85, 2.05, p), lerp(2.5, 3.6, p)],
        camLook: [lerp(1.8, 0.0, p), 1.9, lerp(-1.0, -6.0, p)]
      };
    }
  };
})();
