float wz_h(vec2 p) { p = fract(p * vec2(0.1031, 0.1030) + 0.137); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x * 57.31); }
float wz_n(vec2 uv, vec2 s, float k) {
	vec2 p = uv * s; vec2 i = floor(p); vec2 f = fract(p); f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	vec2 a = mod(i, s) + k; vec2 b = mod(i + 1.0, s) + k;
	return mix(mix(wz_h(a), wz_h(vec2(b.x, a.y)), f.x), mix(wz_h(vec2(a.x, b.y)), wz_h(b), f.x), f.y);
}
float wz_f(vec2 uv, vec2 s, float k) {
	return wz_n(uv, s, k) * 0.5 + wz_n(uv, s * 2.0, k + 7.0) * 0.25 + wz_n(uv, s * 4.0, k + 13.0) * 0.15 + wz_n(uv, s * 8.0, k + 29.0) * 0.1;
}
vec2 wz_r(vec2 i, float k) { float a = 6.28318 * wz_h(i + k); return vec2(cos(a), sin(a)); }
float wz_g(vec2 uv, vec2 s, float k) {   // Gradientenrauschen um 0,5
	vec2 p = uv * s; vec2 i = floor(p); vec2 f = fract(p); vec2 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	float a = dot(wz_r(mod(i, s), k), f); float b = dot(wz_r(mod(i + vec2(1.0, 0.0), s), k), f - vec2(1.0, 0.0));
	float c = dot(wz_r(mod(i + vec2(0.0, 1.0), s), k), f - vec2(0.0, 1.0)); float d = dot(wz_r(mod(i + 1.0, s), k), f - 1.0);
	return 0.5 + 0.7 * mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}
