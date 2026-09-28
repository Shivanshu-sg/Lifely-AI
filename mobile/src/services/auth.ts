import * as SecureStore from "expo-secure-store";
import { apiRequest } from "./api";

const TOKEN_KEY = "lifely_access_token";

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  name: string;
  email: string;
  password: string;
}

export interface AuthResponse {
  access_token: string;
  token_type?: string;
  user?: {
    id?: string | number;
    name?: string;
    email?: string;
  };
}

export async function loginUser(
  data: LoginRequest
): Promise<AuthResponse> {
  const response = await apiRequest<AuthResponse>("/auth/login", {
    method: "POST",
    body: data,
  });

  await SecureStore.setItemAsync(
    TOKEN_KEY,
    response.access_token
  );

  return response;
}

export async function registerUser(
  data: RegisterRequest
): Promise<AuthResponse> {
  const response = await apiRequest<AuthResponse>("/auth/register", {
    method: "POST",
    body: data,
  });

  if (response.access_token) {
    await SecureStore.setItemAsync(
      TOKEN_KEY,
      response.access_token
    );
  }

  return response;
}

export async function getToken(): Promise<string | null> {
  return SecureStore.getItemAsync(TOKEN_KEY);
}

export async function logoutUser(): Promise<void> {
  await SecureStore.deleteItemAsync(TOKEN_KEY);
}