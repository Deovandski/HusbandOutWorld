/** The attributes of a part of the page that shows only while its button is pressed (src/components/PickOne.astro). */
export const shows = (name: string, value: string, first = false) => ({ "data-pick-show": `${name}:${value}`, hidden: !first });
