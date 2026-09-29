import React from "react";
import {
  StyleSheet,
  Text,
  TouchableOpacity,
} from "react-native";

interface Props {
  label: string;
  selected: boolean;
  onPress: () => void;
}

export default function OptionCard({
  label,
  selected,
  onPress,
}: Props) {
  return (
    <TouchableOpacity
      style={[
        styles.container,
        selected && styles.selected,
      ]}
      onPress={onPress}
      activeOpacity={0.8}
    >
      <Text
        style={[
          styles.text,
          selected && styles.selectedText,
        ]}
      >
        {label}
      </Text>

      {selected && (
        <Text style={styles.check}>✓</Text>
      )}
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  container: {
    minHeight: 58,
    borderWidth: 1,
    borderColor: "#D8E0E6",
    borderRadius: 16,
    backgroundColor: "#FFFFFF",

    paddingHorizontal: 18,

    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",

    marginBottom: 12,
  },

  selected: {
    borderColor: "#0B304B",
    backgroundColor: "#EEF5F8",
  },

  text: {
    flex: 1,
    fontSize: 16,
    color: "#26343D",
  },

  selectedText: {
    color: "#0B304B",
    fontWeight: "600",
  },

  check: {
    fontSize: 20,
    color: "#0B304B",
    fontWeight: "700",
  },
});