Shader "Cloudbell/Sky"
{
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
        Cull Off ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"
            struct Varying { float4 vertex : SV_POSITION; float3 ray : TEXCOORD0; };
            Varying vert(float4 pos : POSITION)
            {
                Varying o;
                o.vertex = TransformObjectToHClip(pos.xyz);
                o.ray = pos.xyz;
                return o;
            }
            half4 frag(Varying i) : SV_Target
            {
                float y = saturate(normalize(i.ray).y * 1.5);
                float3 color = lerp(float3(.81,.946,1), float3(.14,.59,.88), pow(y,.65));
                #ifndef UNITY_COLORSPACE_GAMMA
                color = SRGBToLinear(color);
                #endif
                return half4(color,1);
            }
            ENDHLSL
        }
    }
}
