# Input Source

- **Input**: Single eye image
- **Format**: .jpg or .png
- **Color**: RGB
- **Source**: slit-lamp / anterior-segment photographs

# Input Constraints

- **Minimum resolution**: 224 × 224
- **Scope**: Single-eye image only
- **Privacy**: No patient-identifying metadata required

# Preprocessing Expectations

- **Resizing**: Image will be resized to 224 × 224
- **Normalization**: Pixel values normalized to [0,1]
- **Region of Interest**: Lens region assumed to be centrally visible

# Outputs Provided by the System

## Primary Output

### Cataract Severity Grade
- **Scale**: 0 (No Cataract) → 5 (Severe Cataract)
- **Type**: Integer

## Secondary Outputs (Concept Bottleneck)

- **Nuclear Opalescence (NO)**: 0–5
- **Nuclear Color (NC)**: 0–5
- **Cortical Opacity (CO)**: 0–5
- **Posterior Subcapsular Cataract (PSC)**: 0–5

## Confidence Output

- **Overall confidence score**: 0–100%

## Explainability Output

- **Grad-CAM heatmap**: Highlighting affected lens region

# API Output Format (Final)
```json
{
  "severity_grade": 3,
  "concept_scores": {
    "NO": 2.5, // Density/cloudiness
    "NC": 3.0, // Color (yellow/brown)
    "CO": 1.0, // Whiteness
    "PSC": 0.5 // Opacity near posterior capsule
  },
  "confidence": 0.89,
  "heatmap": "base64_encoded_image"
}
```
