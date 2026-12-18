#ifndef HUNDREDFOLD_LAND_WIND
#define HUNDREDFOLD_LAND_WIND
// Low plants bend from the root. High up in a tree everything only trembles a little.
#define HAVE_MESH_MODIFICATION
AttributesMesh ApplyMeshModification(AttributesMesh input, float3 timeParameters)
{
#ifdef ATTRIBUTES_NEED_TEXCOORD0
    float t = timeParameters.x;
    float3 w = GetAbsolutePositionWS(TransformObjectToWorld(input.positionOS));
    float v = saturate(input.uv0.y);
    float k = lerp(v * v * 0.17, 0.045, smoothstep(1.3, 2.4, input.positionOS.y));
    float g = sin(t * 0.8 + w.x * 0.045 + w.z * 0.03) * 0.5 + 0.5;
    float3 move = float3(sin(t * 1.9 + w.x * 0.7 + w.z * 0.4) * 0.30 + g * 1.1, 0, cos(t * 1.5 + w.z * 0.8) * 0.26 + g * 0.35) * k;
    input.positionOS = TransformWorldToObject(GetCameraRelativePositionWS(w + move));
#endif
    return input;
}
#endif
