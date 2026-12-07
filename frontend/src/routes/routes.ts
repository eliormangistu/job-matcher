export const routes = {
  home: "/",
  login: "/login",
  register: "/register",
  cv: "/cv",
  profile: "/profile",
  jobs: "/jobs",
  error: "/error",
  analytics: "/analytics",
  forgotPassword: "/forgot-password",
  resetPassword: "/reset-password",
  jobDetails: (id: number) => `/jobs/${id}`,
};
