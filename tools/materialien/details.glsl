// Mikrodetail: x = Höhe, y = Helligkeit (0,5 = unverändert), z = Rauheit
vec3 wz_holz(vec2 uv, float seed) {   // 4 cm geöltes Eichenholz, Faser längs x
	float z = wz_f(uv, vec2(2.0, 6.0), 3.0 + seed) - 0.5;
	vec2 q = uv + vec2(0.0, z * 0.05);
	float f = wz_n(q, vec2(6.0, 160.0), 5.0) * 0.5 + wz_n(q, vec2(14.0, 256.0), 9.0) * 0.5;
	float ring = 0.5 + 0.5 * sin(6.28318 * (uv.y * 7.0 + z * 2.6));
	float p = 0.0;
	for (int i = 0; i < 3; i++) { float g = float(i); vec2 s = vec2(7.0 + 3.0 * g, 48.0 + 26.0 * g); vec2 c = q * s; c.x += wz_h(vec2(mod(floor(c.y), s.y), 60.0 + g)); vec2 id = mod(floor(c), s); vec2 l = fract(c) - 0.5;
		float len = 0.18 + 0.3 * wz_h(id + g * 19.0); float an = step(0.72, wz_h(id + 71.0 + g)) * (0.25 + 0.75 * ring);
		p = max(p, an * (1.0 - smoothstep(0.7, 1.0, length(vec2(l.x / len, l.y / 0.3))))); }
	float kratz = smoothstep(0.965, 1.0, wz_n(vec2(uv.x + uv.y * 2.0, uv.y), vec2(3.0, 190.0), 33.0)) * 0.25;
	float h = 0.7 + 0.14 * ring + 0.16 * f - 0.6 * p - kratz;
	float b = 0.5 + 0.1 * (0.5 - ring) + 0.22 * (f - 0.5) - 0.26 * p + 0.1 * z + kratz * 0.3;
	return vec3(h, b, clamp(0.42 + 0.45 * p + 0.14 * f - 0.1 * ring, 0.0, 1.0));
}
vec3 wz_teppich(vec2 uv, float seed) {   // 8 x 8 Schlingen aus gezwirntem Garn (Raster wie im Spiel, jede zweite Reihe versetzt)
	vec3 o = vec3(0.05, 0.16, 0.9); vec2 g = uv * 8.0;
	for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
		float ry = floor(g.y) + float(j); float vs = mod(ry, 2.0) * 0.5; float rx = floor(g.x - vs) + float(i); vec2 id = mod(vec2(rx, ry), 8.0);
		vec2 c = vec2(rx + 0.5 + vs, ry + 0.5) + (vec2(wz_h(id + 3.0), wz_h(id + 8.0)) - 0.5) * 0.22;
		float a = (wz_h(id + 15.0) - 0.5) * 0.95; vec2 d = g - c; d = vec2(cos(a) * d.x + sin(a) * d.y, cos(a) * d.y - sin(a) * d.x);
		float e = dot(d / vec2(0.68, 0.6), d / vec2(0.68, 0.6)); if (e > 1.0) continue;
		float hoch = 0.78 + 0.3 * wz_h(id + 27.0); float k = sqrt(1.0 - e) * hoch;
		float zwirn = 0.5 + 0.5 * sin(d.x * 21.0 + d.y * 15.0 + wz_h(id) * 6.0); float haar = wz_n(uv + vec2(0.0, a * 0.02), vec2(128.0, 128.0), id.x + id.y * 8.0);
		float h = k * (0.84 + 0.16 * zwirn) + 0.07 * haar;
		if (h > o.x) o = vec3(h, 0.2 + 0.33 * k + 0.11 * zwirn * k + 0.12 * (haar - 0.5) + 0.12 * (wz_h(id + 40.0) - 0.5), 0.92 - 0.25 * k * zwirn);
	}
	return o;
}
vec3 wz_putz(vec2 uv, float seed) {   // 3 cm feiner Reibeputz mit Rollerstruktur
	float a = wz_g(uv, vec2(7.0, 7.0), 4.0); float b = wz_g(uv, vec2(17.0, 17.0), 11.0); float c = wz_g(uv, vec2(41.0, 41.0), 17.0); float d = wz_g(uv, vec2(97.0, 97.0), 23.0);
	float korn = smoothstep(0.66, 0.86, wz_g(uv, vec2(31.0, 31.0), 31.0)); float loch = smoothstep(0.76, 0.86, wz_g(uv, vec2(19.0, 19.0), 47.0));
	float h = 0.3 * a + 0.34 * smoothstep(0.25, 0.75, b) + 0.2 * c + 0.07 * d + 0.12 * korn - 0.14 * loch;
	return vec3(clamp(h + 0.1, 0.0, 1.0), clamp(0.5 + 0.4 * (h - 0.45), 0.0, 1.0), 0.85);
}
vec3 wz_stoff(vec2 uv, float seed) {   // Leinwandbindung, 16 x 16 Fäden, ungleich dick, mit abstehenden Fasern
	vec2 g = uv * 16.0; vec2 id = mod(floor(g), 16.0); vec2 f = fract(g) - 0.5; float o = mod(id.x + id.y, 2.0);
	float dx = 0.44 + 0.1 * (wz_h(vec2(id.x, 71.0)) - 0.5); float dy = 0.44 + 0.1 * (wz_h(vec2(id.y, 83.0)) - 0.5);
	float ku = sqrt(max(0.0, 1.0 - (f.x * f.x) / (dx * dx))) * (o > 0.5 ? 0.72 + 0.28 * cos(f.y * 3.14159) : 0.72 - 0.4 * cos(f.y * 3.14159));
	float sch = sqrt(max(0.0, 1.0 - (f.y * f.y) / (dy * dy))) * (o > 0.5 ? 0.72 - 0.4 * cos(f.x * 3.14159) : 0.72 + 0.28 * cos(f.x * 3.14159));
	bool oben = ku > sch; float h = max(ku, sch); float laengs = oben ? f.y : f.x; float quer = oben ? f.x : f.y;
	float zw = 0.5 + 0.5 * sin((laengs * 1.0 + quer * 1.3) * 26.0); float haar = wz_n(uv, vec2(180.0, 180.0), oben ? 3.0 : 9.0);
	float ton = oben ? wz_h(vec2(id.x, 5.0)) : wz_h(vec2(id.y, 6.0));
	return vec3(h * (0.88 + 0.12 * zw) + 0.05 * haar, 0.24 + 0.32 * h + 0.07 * zw * h + 0.13 * (ton - 0.5) + 0.12 * (haar - 0.5), 0.9 - 0.2 * h);
}
