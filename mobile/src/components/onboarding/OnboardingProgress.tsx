import React from "react";
import { StyleSheet, View } from "react-native";

interface Props {
  current: number;
  total?: number;
}

export default function OnboardingProgress({
  current,
  total = 7,
}: Props) {
  return (
    <View style={styles.container}>
      {Array.from({ length: total }).map((_, index) => (
        <View
          key={index}
          style={[
            styles.segment,
            index < current && styles.activeSegment,
          ]}
        />
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flexDirection: "row",
    gap: 5,
    marginBottom: 35,
  },

  segment: {
    flex: 1,
    height: 4,
    borderRadius: 4,
    backgroundColor: "#DCE4E8",
  },

  activeSegment: {
    backgroundColor: "#0B304B",
  },
});