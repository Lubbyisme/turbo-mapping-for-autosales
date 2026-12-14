const fs = require('fs');
const path = require('path');

const iconDir = path.join(__dirname, 'icons');

if (!fs.existsSync(iconDir)) {
  fs.mkdirSync(iconDir, { recursive: true });
}

const createIcon = (size) => {
  const svg = `
<svg xmlns="http://www.w3.org/2000/svg" width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">
  <defs>
    <linearGradient id="grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#667eea"/>
      <stop offset="100%" style="stop-color:#764ba2"/>
    </linearGradient>
  </defs>
  <rect width="${size}" height="${size}" rx="${size * 0.2}" fill="url(#grad)"/>
  <text x="${size/2}" y="${size/2 + size*0.15}" font-family="Arial" font-size="${size*0.45}" fill="white" text-anchor="middle" font-weight="bold">R</text>
</svg>
  `.trim();
  return svg;
};

const sizes = [16, 32, 48, 128];

sizes.forEach(size => {
  const svg = createIcon(size);
  fs.writeFileSync(path.join(iconDir, `icon${size}.svg`), svg);
  
  console.log(`Created icon${size}.svg`);
});

console.log('All icons created successfully!');