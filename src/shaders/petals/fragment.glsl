uniform sampler2D uMap;
uniform float uInside;

varying vec2 vUv;
varying float vFade;

void main()
{
    vec4 color = texture2D(uMap, vUv);
    gl_FragColor = vec4(color.rgb, color.a * vFade * uInside);
    #include <colorspace_fragment>
}
