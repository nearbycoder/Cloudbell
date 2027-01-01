Shader "Cloudbell/Sun"
{
    Properties { _Breeze ("Wind strength", Float) = 0 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float _Breeze;
            CBUFFER_END
            struct Input { float4 vertex : POSITION; float3 normal : NORMAL; float4 color : COLOR; };
            struct Varying { float4 vertex : SV_POSITION; float3 color : COLOR; };
            Varying vert(Input v)
            {
                Varying o;
                float3 positionWS = TransformObjectToWorld(v.vertex.xyz);
                float wave = sin(_Time.y * 1.8 + positionWS.z * 1.3 + positionWS.x);
                positionWS.x += wave * _Breeze * v.vertex.y * v.vertex.y * .085;
                o.vertex = TransformWorldToHClip(positionWS);
                float3 normal = TransformObjectToWorldNormal(v.normal);
                float light = max(0, dot(normal, normalize(float3(-.48,.85,-.38))));
                float3 tint = float3(.73,.78,.87) + light * float3(.42,.35,.24);
                float mist = smoothstep(18,88, o.vertex.w);
                o.color = lerp(v.color.rgb * tint,float3(.79,.93,.98),mist);
                #ifndef UNITY_COLORSPACE_GAMMA
                o.color = SRGBToLinear(o.color);
                #endif
                return o;
            }
            half4 frag(Varying i) : SV_Target { return half4(i.color, 1); }
            ENDHLSL
        }
    }
}
