uniform vec3 uColor;
uniform vec3 uLampColor;
uniform float uSpacing;
uniform vec2 uSizes[COUNT];

varying vec2 vPosition;

void main()
{
    float nearest = floor(vPosition.x / uSpacing + 0.5);
    vec2 local = vec2(vPosition.x - nearest * uSpacing, vPosition.y);

    // Opening behind the canvas
    // The wall is a ring: the sizes start again after the last one
    int index = int(nearest) % COUNT;
    vec2 size = uSizes[index < 0 ? index + COUNT : index];
    if(abs(local.x) < size.x && abs(local.y) < size.y)
        discard;

    // One lamp above each painting
    float lamps = 0.0;
    for(float i = -2.0; i <= 2.0; i++)
    {
        vec2 offset = vec2(vPosition.x - (nearest + i) * uSpacing, vPosition.y - 0.25) / vec2(1.25, 1.65);
        lamps += exp(-dot(offset, offset));
    }

    // Shadow of the frame, falling downwards
    vec2 outside = max(abs(local - vec2(0.0, -0.09)) - size - 0.04, 0.0);
    float shadow = exp(-dot(outside, outside) * 60.0) * 0.55;

    vec3 color = uColor * (0.09 + uLampColor * lamps * 1.2) * (1.0 - shadow);

    // Grain, so the soft light doesn't show bands
    float grain = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453);

    gl_FragColor = vec4(color, 1.0);
    #include <colorspace_fragment>
    gl_FragColor.rgb += (grain - 0.5) / 128.0;
}
