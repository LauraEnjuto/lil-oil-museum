uniform sampler2D uMap;
uniform vec2 uLight;
uniform float uLightStrength;
uniform float uOpacity;
uniform float uSoftEdge;
uniform float uInside;
// Corner and size of the layer, measured in canvases
uniform vec4 uOnCanvas;

varying vec2 vUv;

#include ../includes/relief.glsl

void main()
{
    vec4 color = texture2D(uMap, vUv);

    // Shapes cut by the canvas dissolve once inside
    vec2 edge = smoothstep(0.0, 0.05, vUv) * smoothstep(0.0, 0.05, 1.0 - vUv);
    color.a *= mix(1.0, edge.x * edge.y, uSoftEdge * smoothstep(0.1, 0.5, uInside));

    // Pressed against the canvas, each layer takes the light exactly like it, so one can replace the other unseen
    vec2 place = mix(uOnCanvas.xy + vUv * uOnCanvas.zw, vUv, uInside);
    vec2 texel = mix(1.0 / uOnCanvas.zw, vec2(1.0), uInside) / 900.0;
    color.rgb = lightPaint(uMap, vUv, place, texel, color.rgb, uLight, uLightStrength);

    gl_FragColor = vec4(color.rgb, color.a * uOpacity);
    #include <colorspace_fragment>
}
