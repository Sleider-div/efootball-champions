export default {
  server: {
    proxy: {
      "/api": { target: "http://api:8000", rewrite: (path) => path.replace(/^\/api/, "") },
    },
  },
};
