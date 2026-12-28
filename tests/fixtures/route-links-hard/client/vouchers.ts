const BASE = "journal-vouchers";
export const unposted = () => http.get<Voucher[]>(BASE + "/unposted-list");
export const post = (id: number) => http.post(BASE + "/" + id + "/post-voucher");
export const load = (id: number) => http.get(`${BASE}/${id}`);
export const save = (v: Voucher) => http.put("journal-vouchers/" + v.id, v);
