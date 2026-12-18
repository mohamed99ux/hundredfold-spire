using UnityEditor;
using UnityEngine;

namespace HundredfoldSpire.EditorTools
{
    /// <summary>Gives the pictures and models of the big land the right settings the first time Unity reads them.</summary>
    class LandImport : AssetPostprocessor
    {
        bool Mine => assetPath.StartsWith("Assets/HundredfoldSpire/Land/");

        void OnPreprocessTexture()
        {
            if (!Mine) return;
            var t = (TextureImporter)assetImporter; string n = System.IO.Path.GetFileNameWithoutExtension(assetPath);
            if (assetPath.Contains("/Data/")) { t.sRGBTexture = false; t.mipmapEnabled = false; t.isReadable = true; t.maxTextureSize = 4096; t.npotScale = TextureImporterNPOTScale.None; t.textureCompression = TextureImporterCompression.Uncompressed; return; }
            bool normal = n.EndsWith("_Normal"), mask = n.EndsWith("_Mask"), leaf = n.StartsWith("P_") || n.StartsWith("Plants") || n.StartsWith("Far_Trees") || n.Contains("leaves");
            t.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
            t.sRGBTexture = !normal && !mask; t.mipmapEnabled = true; t.anisoLevel = n.StartsWith("Ground_") ? 8 : 4;
            t.maxTextureSize = n.StartsWith("Far_Land") ? 4096 : 2048; t.wrapMode = TextureWrapMode.Repeat; t.textureCompression = TextureImporterCompression.Compressed;
            if (leaf && !normal)
            {
                t.alphaIsTransparency = true; t.mipMapsPreserveCoverage = true; t.alphaTestReferenceValue = 0.4f;
                bool row = n == "P_Wheat_Albedo" || n == "P_Barley_Albedo" || n == "P_Oats_Albedo" || n == "P_Hay_Albedo" || n == "P_Turnip_Albedo" || n == "P_Grass_Albedo";
                if (row) { t.wrapModeU = TextureWrapMode.Repeat; t.wrapModeV = TextureWrapMode.Clamp; }
                if (n == "Far_Trees_Albedo") t.wrapMode = TextureWrapMode.Clamp;
            }
        }

        void OnPreprocessModel()
        {
            if (!Mine) return;
            var i = (ModelImporter)assetImporter;
            i.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription;
            i.importNormals = ModelImporterNormals.Import; i.importTangents = ModelImporterTangents.CalculateMikk;
            i.isReadable = assetPath.EndsWith("Land_Plants.fbx"); // the grass makes its own lighter version
            i.importAnimation = false; i.importCameras = false; i.importLights = false; i.importBlendShapes = false; i.animationType = ModelImporterAnimationType.None;
        }
    }
}
