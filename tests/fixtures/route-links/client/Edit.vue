<template>
  <!-- old: this.post('ItemTransactions-Sales/purge-all') -->
  <b-button @click="save">save</b-button>
</template>
<script>
export default {
  methods: {
    save() {
      const url = "ItemTransactions-Sales";
      return this.create({ url, data: this.model });
    },
    update(id) {
      // this.get("ItemTransactions-Sales/legacy-report")
      return this.put(`ItemTransactions-Sales/${id}`, this.model);
    },
  },
};
</script>
