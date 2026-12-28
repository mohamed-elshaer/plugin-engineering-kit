<template><div /></template>
<script>
export default {
  methods: {
    balances() { return api.get(`${process.env.VUE_APP_URL}/stock-items/balances`); },
    remove(id) { return api.delete("stock-items/" + id); },
    print() { return api.post("print-center/jobs"); },
  },
};
</script>
