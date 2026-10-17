document.querySelectorAll("*").forEach((element) => {
  for (const attribute of element.attributes) {
    if (!attribute.name.startsWith("data-css-")) continue;
    const property = attribute.name.slice("data-css-".length);
    element.style.setProperty(`--template-${property}`, attribute.value);
  }
});
