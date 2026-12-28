export const lookup = () => api.get("store-houses/lookup-list");
export const remove = (id) => api.delete(`store-houses/${id}`);
export const merge = () => api.post("/api/store-houses/Merge");
export const print = (job) => api.post("print-jobs", job);
export const ping = () => fetch("/health-check");
export const routes = [{ path: "/store-houses/lookup-list" }];
