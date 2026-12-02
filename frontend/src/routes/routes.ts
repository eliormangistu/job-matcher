export const routes = {
  home: "/",
  login: "/login",
  register: "/register",
  cv: "/cv",
  profile: "/profile",
  jobs: "/jobs",
  error: "/error",
  analytics: "/analytics",
  jobDetails: (id: number) => `/jobs/${id}`,
};
