import type maplibregl from 'maplibre-gl';

function drawRoundedRect(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  w: number,
  h: number,
  r: number
) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}

function makeBadgeCanvas(
  size: number,
  bgColor: string,
  borderColor: string,
  drawGlyph: (ctx: CanvasRenderingContext2D, c: number) => void,
  isInterchange = false
): ImageData {
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d')!;
  const c = size / 2;

  // Soft drop shadow
  ctx.save();
  ctx.shadowColor = 'rgba(15, 23, 42, 0.25)';
  ctx.shadowBlur = 4;
  ctx.shadowOffsetY = 2;

  if (isInterchange) {
    // Outer interchange ring
    ctx.beginPath();
    ctx.arc(c, c, c - 4, 0, Math.PI * 2);
    ctx.fillStyle = '#FFFFFF';
    ctx.fill();
    ctx.lineWidth = 3;
    ctx.strokeStyle = '#B45309';
    ctx.stroke();
  } else {
    drawRoundedRect(ctx, 5, 5, size - 10, size - 10, 12);
    ctx.fillStyle = bgColor;
    ctx.fill();
    ctx.lineWidth = 2.5;
    ctx.strokeStyle = borderColor;
    ctx.stroke();
  }
  ctx.restore();

  if (isInterchange) {
    ctx.beginPath();
    ctx.arc(c, c, c - 9, 0, Math.PI * 2);
    ctx.fillStyle = bgColor;
    ctx.fill();
  }

  ctx.fillStyle = '#FFFFFF';
  ctx.strokeStyle = '#FFFFFF';
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  drawGlyph(ctx, c);

  return ctx.getImageData(0, 0, size, size);
}

export function registerAtlasMapIcons(map: maplibregl.Map) {
  const S = 52; // 2x retina -> 26px logical size

  const icons: Array<{ id: string; data: ImageData }> = [
    {
      id: 'icon-bus',
      data: makeBadgeCanvas(S, '#B45309', '#FFFFFF', (ctx, c) => {
        // Bus body
        drawRoundedRect(ctx, c - 9, c - 10, 18, 17, 3);
        ctx.fill();
        ctx.fillStyle = '#B45309';
        drawRoundedRect(ctx, c - 6.5, c - 7.5, 13, 6.5, 1.5);
        ctx.fill();
        // Headlights & wheels
        ctx.fillStyle = '#B45309';
        ctx.beginPath();
        ctx.arc(c - 4.5, c + 3, 1.5, 0, Math.PI * 2);
        ctx.arc(c + 4.5, c + 3, 1.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = '#FFFFFF';
        ctx.fillRect(c - 6.5, c + 7, 3, 3);
        ctx.fillRect(c + 3.5, c + 7, 3, 3);
      }),
    },
    {
      id: 'icon-rail',
      data: makeBadgeCanvas(S, '#1E3A8A', '#FFFFFF', (ctx, c) => {
        // Train front
        drawRoundedRect(ctx, c - 8, c - 11, 16, 17, 4);
        ctx.fill();
        ctx.fillStyle = '#1E3A8A';
        drawRoundedRect(ctx, c - 5.5, c - 8, 11, 6, 1.5);
        ctx.fill();
        ctx.beginPath();
        ctx.arc(c - 3.5, c + 2, 1.4, 0, Math.PI * 2);
        ctx.arc(c + 3.5, c + 2, 1.4, 0, Math.PI * 2);
        ctx.fill();
        // Rails
        ctx.strokeStyle = '#FFFFFF';
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.moveTo(c - 5, c + 6.5);
        ctx.lineTo(c - 8, c + 11);
        ctx.moveTo(c + 5, c + 6.5);
        ctx.lineTo(c + 8, c + 11);
        ctx.stroke();
      }),
    },
    {
      id: 'icon-metro',
      data: makeBadgeCanvas(S, '#0F766E', '#FFFFFF', (ctx, c) => {
        // Crisp 'M' emblem
        ctx.lineWidth = 3.2;
        ctx.beginPath();
        ctx.moveTo(c - 8, c + 7);
        ctx.lineTo(c - 8, c - 7);
        ctx.lineTo(c, c + 2);
        ctx.lineTo(c + 8, c - 7);
        ctx.lineTo(c + 8, c + 7);
        ctx.stroke();
      }),
    },
    {
      id: 'icon-metro-interchange',
      data: makeBadgeCanvas(
        S + 8,
        '#0F766E',
        '#FFFFFF',
        (ctx, c) => {
          // Interchange 'M' + arrows feel
          ctx.lineWidth = 3;
          ctx.beginPath();
          ctx.moveTo(c - 7, c + 6);
          ctx.lineTo(c - 7, c - 6);
          ctx.lineTo(c, c + 1.5);
          ctx.lineTo(c + 7, c - 6);
          ctx.lineTo(c + 7, c + 6);
          ctx.stroke();
        },
        true
      ),
    },
    {
      id: 'icon-air',
      data: makeBadgeCanvas(S, '#0369A1', '#FFFFFF', (ctx, c) => {
        // Airplane silhouette
        ctx.beginPath();
        ctx.moveTo(c, c - 11);
        ctx.lineTo(c + 2.2, c - 4);
        ctx.lineTo(c + 11, c + 1);
        ctx.lineTo(c + 11, c + 3.8);
        ctx.lineTo(c + 2.2, c + 1.2);
        ctx.lineTo(c + 2.2, c + 7.5);
        ctx.lineTo(c + 5.5, c + 9.5);
        ctx.lineTo(c + 5.5, c + 11.2);
        ctx.lineTo(c, c + 9.8);
        ctx.lineTo(c - 5.5, c + 11.2);
        ctx.lineTo(c - 5.5, c + 9.5);
        ctx.lineTo(c - 2.2, c + 7.5);
        ctx.lineTo(c - 2.2, c + 1.2);
        ctx.lineTo(c - 11, c + 3.8);
        ctx.lineTo(c - 11, c + 1);
        ctx.lineTo(c - 2.2, c - 4);
        ctx.closePath();
        ctx.fill();
      }),
    },
    {
      id: 'icon-water',
      data: makeBadgeCanvas(S, '#0E7490', '#FFFFFF', (ctx, c) => {
        // Ferry hull + wave
        ctx.beginPath();
        ctx.moveTo(c - 5, c - 8);
        ctx.lineTo(c + 5, c - 8);
        ctx.lineTo(c + 7, c - 2);
        ctx.lineTo(c - 7, c - 2);
        ctx.closePath();
        ctx.fill();
        ctx.beginPath();
        ctx.moveTo(c - 10, c - 1);
        ctx.lineTo(c + 10, c - 1);
        ctx.lineTo(c + 7, c + 5);
        ctx.lineTo(c - 7, c + 5);
        ctx.closePath();
        ctx.fill();
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.moveTo(c - 10, c + 8.5);
        ctx.quadraticCurveTo(c - 5, c + 5.5, c, c + 8.5);
        ctx.quadraticCurveTo(c + 5, c + 11.5, c + 10, c + 8.5);
        ctx.stroke();
      }),
    },
    {
      id: 'icon-metro-hub',
      data: makeBadgeCanvas(60, '#0F766E', '#FFFFFF', (ctx, c) => {
        // Metro shield with bold M
        ctx.lineWidth = 3.5;
        ctx.beginPath();
        ctx.moveTo(c - 9, c + 8);
        ctx.lineTo(c - 9, c - 8);
        ctx.lineTo(c, c + 2.5);
        ctx.lineTo(c + 9, c - 8);
        ctx.lineTo(c + 9, c + 8);
        ctx.stroke();
      }, true),
    },
  ];

  for (const icon of icons) {
    if (!map.hasImage(icon.id)) {
      map.addImage(icon.id, icon.data, { pixelRatio: 2 });
    }
  }
}
