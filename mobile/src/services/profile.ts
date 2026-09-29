import { apiRequest } from "./api";
import { getToken } from "./auth";

export interface CreateProfileRequest {
  display_name: string;
  dob: string;
  disability_type: string;
  profession: string;
  mobility_type: string;
  assistive_device: string;
  accessibility_notes: string;
  routine_description: string;
}

export interface ProfileResponse {
  id: number;
  user_id: number;
  display_name: string;
  dob: string;
  disability_type: string;
  profession: string;
  mobility_type: string;
  assistive_device: string;
  accessibility_notes: string;
  routine_description: string;
}

export async function createProfile(
  data: CreateProfileRequest
): Promise<ProfileResponse> {
  const token = await getToken();

  if (!token) {
    throw new Error(
      "You are not logged in. Please log in again."
    );
  }

  return apiRequest<ProfileResponse>("/profile", {
    method: "POST",
    body: data,
    token,
  });
}