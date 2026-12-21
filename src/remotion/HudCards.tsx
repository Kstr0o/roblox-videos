// Game-style cards over the picture (21/12), as on the reference stories: a dark panel with bright corner brackets, a small
// title and a big value ("LEGENDARY HEIRLOOM / x25,000 DAMAGE"). Drawn in the DOM like the captions, upper third of the frame.
import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { useCaptionFont } from "./Captions";

/** color = frame and title (meaning: gold = info, green = good, red = danger, violet = magic); value2 = a second line in color2 */
export type HudCard = { f: number; dur: number; title: string; value: string; color?: string; value2?: string; color2?: string; valueColor?: string };

export const HudCards: React.FC<{ cards: HudCard[] }> = ({ cards }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const ready = useCaptionFont();
  const card = cards.find((c) => frame >= c.f && frame < c.f + c.dur);
  if (!ready || !card) return null;
  const k = height / 960, t = frame - card.f, left = card.f + card.dur - frame;
  const pop = interpolate(t, [0, 4, 7], [0.6, 1.08, 1], { extrapolateRight: "clamp" });
  const alpha = Math.min(interpolate(t, [0, 3], [0, 1], { extrapolateRight: "clamp" }), interpolate(left, [0, 4], [0, 1], { extrapolateRight: "clamp" }));
  const col = card.color ?? "#FFD83B", w = width * 0.74, arm = 26 * k, line = 5 * k;
  const corner = (top: boolean, leftSide: boolean): React.CSSProperties => ({
    position: "absolute", width: arm, height: arm, [top ? "top" : "bottom"]: -line, [leftSide ? "left" : "right"]: -line,
    [top ? "borderTop" : "borderBottom"]: `${line}px solid ${col}`, [leftSide ? "borderLeft" : "borderRight"]: `${line}px solid ${col}`,
  });
  return (
    <div style={{ position: "absolute", left: (width - w) / 2, top: height * 0.13, width: w, opacity: alpha, transform: `scale(${pop})`,
      background: "rgba(22,20,34,0.86)", border: `${2 * k}px solid ${col}55`, boxShadow: `0 0 ${22 * k}px ${col}66`, padding: `${14 * k}px ${10 * k}px ${16 * k}px`,
      textAlign: "center", fontFamily: "CaptionFont", fontWeight: 700 }}>
      {[corner(true, true), corner(true, false), corner(false, true), corner(false, false)].map((st, i) => <div key={i} style={st} />)}
      <div style={{ color: col, fontSize: 19 * k, letterSpacing: 1.5 * k, textTransform: "uppercase" }}>{card.title}</div>
      <div style={{ width: "62%", height: 3 * k, background: col, margin: `${8 * k}px auto ${10 * k}px`, opacity: 0.85 }} />
      <div style={{ color: card.valueColor ?? "#FFFFFF", fontSize: 44 * k, lineHeight: 1.1, textTransform: "uppercase", WebkitTextStroke: `${3 * k}px #000`, paintOrder: "stroke fill" }}>{card.value}</div>
      {card.value2 ? <div style={{ color: card.color2 ?? "#FF5A4A", fontSize: 36 * k, lineHeight: 1.15, textTransform: "uppercase", WebkitTextStroke: `${3 * k}px #000`, paintOrder: "stroke fill" }}>{card.value2}</div> : null}
    </div>
  );
};
