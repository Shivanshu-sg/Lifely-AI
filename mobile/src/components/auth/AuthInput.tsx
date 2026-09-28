import React, { useState } from 'react';
import {
  StyleSheet,
  Text,
  TextInput,
  TextInputProps,
  TouchableOpacity,
  View,
} from 'react-native';

import { colors, radius, spacing } from '../../theme';

interface AuthInputProps extends TextInputProps {
  label: string;
  icon?: string;
  isPassword?: boolean;
}

export default function AuthInput({
  label,
  icon,
  isPassword = false,
  ...props
}: AuthInputProps) {
  const [showPassword, setShowPassword] = useState(false);

  return (
    <View style={styles.container}>
      <Text style={styles.label}>
        {label}
      </Text>

      <View style={styles.inputContainer}>
        {icon && (
          <Text style={styles.icon}>
            {icon}
          </Text>
        )}

        <TextInput
          {...props}
          style={styles.input}
          placeholderTextColor="#94A3B8"
          secureTextEntry={isPassword && !showPassword}
          autoCapitalize="none"
        />

        {isPassword && (
          <TouchableOpacity
            onPress={() => setShowPassword(!showPassword)}
            style={styles.eyeButton}
            accessibilityLabel={
              showPassword
                ? 'Hide password'
                : 'Show password'
            }
          >
            <Text style={styles.eye}>
              {showPassword ? '◉' : '○'}
            </Text>
          </TouchableOpacity>
        )}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    marginBottom: spacing.lg,
  },

  label: {
    fontSize: 14,
    fontWeight: '600',
    color: colors.text,
    marginBottom: spacing.sm,
  },

  inputContainer: {
    height: 54,

    flexDirection: 'row',
    alignItems: 'center',

    borderWidth: 1,
    borderColor: colors.border,

    borderRadius: radius.md,

    backgroundColor: colors.surface,

    paddingHorizontal: spacing.md,
  },

  icon: {
    fontSize: 17,
    marginRight: spacing.sm,
    color: colors.textSecondary,
  },

  input: {
    flex: 1,

    height: '100%',

    fontSize: 15,
    color: colors.text,
  },

  eyeButton: {
    width: 40,
    height: 50,

    alignItems: 'center',
    justifyContent: 'center',
  },

  eye: {
    fontSize: 18,
    color: colors.textSecondary,
  },
});