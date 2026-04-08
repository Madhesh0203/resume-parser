import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:8000",
  headers: {
    Accept: "application/json",
  },
});

export async function parseResume(file) {
  const formData = new FormData();
  formData.append("file", file);

  const response = await api.post("/parse-resume", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });

  return response.data;
}

export default api;

