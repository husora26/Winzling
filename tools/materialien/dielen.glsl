// Eichendielen: 1,2 m Kachel, 8 Reihen zu 15 cm. rgb = Farbe, a = Höhe
vec4 wz_dielen(vec2 uv, float seed) {
	float r = floor(uv.y * 8.0); float v = fract(uv.y * 8.0);
	float x = fract(uv.x + wz_h(vec2(r, 3.0 + seed)));
	float s = 0.38 + 0.26 * wz_h(vec2(r, 9.0 + seed));
	float w = step(s, x); float id = r * 2.0 + w;
	float dx = min(min(x, 1.0 - x), abs(x - s)) * 8.0;   // Abstand zum Stoß in Dielenbreiten
	float dy = min(v, 1.0 - v);
	float k = id * 31.0 + 5.0;
	float z = wz_f(uv, vec2(3.0, 16.0), k) - 0.5;
	float mitte = 0.2 + 0.6 * wz_h(vec2(id, 41.0));
	float bogen = (v - mitte) * (1.0 + 1.1 * wz_n(uv, vec2(2.0, 8.0), k + 3.0)) + z * 0.42;
	float ast = 0.0;
	vec2 ap = vec2((x - (w > 0.5 ? mix(s, 1.0, 0.5) : s * 0.45)) * 8.0, v - 0.25 - 0.5 * wz_h(vec2(id, 77.0)));
	if (wz_h(vec2(id, 55.0)) > 0.62) { float q = length(ap * vec2(0.55, 1.35)); ast = exp(-q * q * 90.0); bogen += 0.34 * exp(-q * 7.0); }
	float ringe = fract(abs(bogen) * (9.0 + 7.0 * wz_h(vec2(id, 21.0))));
	float spaet = smoothstep(0.25, 0.92, ringe) * (1.0 - smoothstep(0.94, 1.0, ringe));
	float faser = wz_n(uv, vec2(24.0, 1024.0), k) * 0.6 + wz_n(uv, vec2(64.0, 1536.0), k + 5.0) * 0.4;
	float pore = smoothstep(0.7, 0.86, wz_n(uv, vec2(72.0, 900.0), k + 11.0)) * (0.35 + 0.65 * spaet);
	float spiegel = smoothstep(0.72, 0.9, wz_n(uv + vec2(0.0, z * 0.01), vec2(46.0, 110.0), k + 17.0)) * 0.5;
	float ton = wz_h(vec2(id, 13.0));
	vec3 hell = mix(vec3(0.80, 0.60, 0.40), vec3(0.70, 0.49, 0.30), ton); vec3 dunkel = mix(vec3(0.55, 0.35, 0.19), vec3(0.47, 0.29, 0.155), ton);
	vec3 c = mix(hell, dunkel, spaet * 0.55 + 0.25 * wz_n(uv, vec2(4.0, 32.0), k + 23.0));
	c *= 0.9 + 0.2 * faser; c = mix(c, dunkel * 0.62, pore * 0.6); c = mix(c, hell * 1.07, spiegel * 0.35);
	c = mix(c, vec3(0.23, 0.125, 0.06), clamp(ast * 1.1, 0.0, 0.88));
	c *= 0.94 + 0.12 * wz_n(uv, vec2(8.0, 8.0), 91.0);
	float fuge = min(dy, dx); float kante = smoothstep(0.004, 0.03, fuge);
	c *= mix(0.62, 1.0, kante); c = mix(vec3(0.13, 0.08, 0.045), c, smoothstep(0.004, 0.0095, fuge));
	float h = 0.75 - 0.05 * spaet - 0.25 * pore + 0.05 * faser; h *= smoothstep(0.003, 0.035, fuge);
	return vec4(c, h);
}
