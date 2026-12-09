import React from "react";
import { registerRoot, Composition, AbsoluteFill, useCurrentFrame, interpolate } from "remotion";

const TitleCard = ({ text }) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 20], [0, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: "#111", justifyContent: "center", alignItems: "center" }}>
      <h1 style={{ color: "#ffd400", fontSize: 110, fontFamily: "sans-serif", opacity }}>{text}</h1>
    </AbsoluteFill>
  );
};

const Root = () => (
  <Composition id="TitleCard" component={TitleCard} durationInFrames={60} fps={30}
    width={1280} height={720} defaultProps={{ text: "Remotion works" }} />
);

registerRoot(Root);
