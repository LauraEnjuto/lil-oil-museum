uniform float uTime;
uniform float uInside;
uniform float uSway;
uniform float uVolume;
uniform float uBreath;
uniform sampler2D uHeightMap;

varying vec2 vUv;

void main()
{
    vec3 newPosition = position;

    // Volume and breathing
    float height = texture2D(uHeightMap, uv).r;
    float breath = sin(uTime * 2.1) * 0.5 + 0.5;
    newPosition.z += height * uVolume * uInside;
    newPosition.xy += (uv - vec2(0.5, 0.48)) * height * breath * uBreath * uVolume * 0.045 * uInside;

    // Breeze
    float gust = sin(uTime * 0.9 + uv.x * 5.0 + uv.y * 3.0) + sin(uTime * 1.7 + uv.y * 7.0) * 0.4;
    newPosition.x += gust * uSway * uv.y * uInside;
    newPosition.y += gust * uSway * 0.4 * uInside;

    gl_Position = projectionMatrix * modelViewMatrix * vec4(newPosition, 1.0);

    // Varyings
    vUv = uv;
}
