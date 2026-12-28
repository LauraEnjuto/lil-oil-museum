// Fakes the thickness of the oil: brighter paint reads as higher paint
float paintHeight(sampler2D map, vec2 uv)
{
    return dot(texture2D(map, uv).rgb, vec3(0.35, 0.45, 0.2));
}

// `place` is where the light is measured from and `texel` the thickness of the strokes, both in the space of the canvas or the layer
vec3 lightPaint(sampler2D map, vec2 uv, vec2 place, vec2 texel, vec3 color, vec2 lightPosition, float strength)
{
    vec2 slope = vec2(
        paintHeight(map, uv + vec2(texel.x, 0.0)) - paintHeight(map, uv - vec2(texel.x, 0.0)),
        paintHeight(map, uv + vec2(0.0, texel.y)) - paintHeight(map, uv - vec2(0.0, texel.y))
    );
    vec3 normal = normalize(vec3(- slope * 5.0, 1.0));

    // Low raking light that follows the pointer
    vec3 toLight = vec3(lightPosition - place, 0.45);
    float falloff = 1.0 / (1.0 + dot(toLight.xy, toLight.xy) * 1.2);
    toLight = normalize(toLight);
    float shade = dot(normal, toLight) - toLight.z;
    float gloss = pow(max(dot(normal, normalize(toLight + vec3(0.0, 0.0, 1.0))), 0.0), 60.0) * length(slope);

    vec3 lit = color * (0.72 + falloff * 0.42 + shade * 0.7) + gloss * falloff * 0.5;
    return mix(color, lit, strength);
}
