[ComponentEditorProps(category: "Andx/Fennek", description: "Live picture of the reversing camera on the driver's screen")]
class Andx_FennekRearCameraComponentClass : ScriptComponentClass
{
}

//! Shows what is behind the vehicle on every surface with the material "$rendertarget".
//! Drawing the world twice costs frames, so the camera only runs for the driver and only while reversing.
class Andx_FennekRearCameraComponent : ScriptComponent
{
	[Attribute(defvalue: "{EF091399D840192D}UI/layouts/Sights/PictureInPictureSightsLayout.layout", uiwidget: UIWidgets.ResourceNamePicker, desc: "Layout with the widgets RTTexture0 and RenderTarget0", params: "layout")]
	protected ResourceName m_sLayout;

	[Attribute(defvalue: "0 1.5 -2.8", uiwidget: UIWidgets.Coords, desc: "Position of the lens")]
	protected vector m_vPosition;

	[Attribute(defvalue: "20", uiwidget: UIWidgets.EditBox, desc: "Degrees the camera looks down")]
	protected float m_fDown;

	[Attribute(defvalue: "75", uiwidget: UIWidgets.EditBox, desc: "Vertical field of view in degrees")]
	protected float m_fFov;

	[Attribute(defvalue: "0.4", uiwidget: UIWidgets.EditBox, desc: "Share of the screen resolution used for the picture")]
	protected float m_fResolution;

	[Attribute(defvalue: "4", uiwidget: UIWidgets.EditBox, desc: "Seconds the picture stays on after reversing")]
	protected float m_fAfter;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Material of the thermal effect if it is a thermal camera", params: "emat")]
	protected ResourceName m_sThermalMaterial;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Picture that lies over the camera's, such as the width of the vehicle", params: "edds")]
	protected ResourceName m_sOverlay;

	[Attribute("0", UIWidgets.EditBox, desc: "How much the picture is darkened, 0 to 1. The thermal effect is much brighter than the cabin")]
	protected float m_fDim;

	protected static const int THERMAL_PRIORITY = 11;
	protected static const int CAMERA = 9;
	protected static const int INTERVAL = 200;
	protected static const float SPEED = -0.3;

	protected float m_fLeft;
	protected Widget m_wRoot;
	protected RTTextureWidget m_wTexture;
	protected ScriptCamera m_Camera;

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (GetGame().InPlayMode() && RplSession.Mode() != RplMode.Dedicated)
			GetGame().GetCallqueue().CallLater(Check, INTERVAL, true, owner);
	}

	//------------------------------------------------------------------------------------------------
	protected bool IsDriver(IEntity owner)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(SCR_PlayerController.GetLocalControlledEntity());
		if (!character || !character.IsInVehicle())
			return false;

		BaseCompartmentSlot seat = character.GetCompartmentAccessComponent().GetCompartment();
		return seat && seat.GetOwner() == owner && seat.IsPiloting();
	}

	//------------------------------------------------------------------------------------------------
	protected bool IsReversing(IEntity owner)
	{
		Physics physics = owner.GetPhysics();
		return physics && owner.VectorToLocal(physics.GetVelocity())[2] < SPEED;
	}

	//------------------------------------------------------------------------------------------------
	protected void Check(IEntity owner)
	{
		if (!owner)
			return;

		if (!IsDriver(owner))
			m_fLeft = 0;
		else if (IsReversing(owner))
			m_fLeft = m_fAfter;
		else
			m_fLeft -= INTERVAL * 0.001;

		if (m_fLeft > 0 && !m_wRoot)
			SwitchOn(owner);
		else if (m_fLeft <= 0 && m_wRoot)
			SwitchOff(owner);
	}

	//------------------------------------------------------------------------------------------------
	bool IsOn()
	{
		return m_wRoot != null;
	}

	//------------------------------------------------------------------------------------------------
	protected void SwitchOn(IEntity owner)
	{
		m_wRoot = GetGame().GetWorkspace().CreateWidgets(m_sLayout);
		if (!m_wRoot)
			return;

		m_wTexture = RTTextureWidget.Cast(m_wRoot.FindAnyWidget("RTTexture0"));
		RenderTargetWidget target = RenderTargetWidget.Cast(m_wRoot.FindAnyWidget("RenderTarget0"));
		BaseWorld world = owner.GetWorld();
		m_Camera = ScriptCamera.Cast(GetGame().SpawnEntity(ScriptCamera, world));
		if (!m_wTexture || !target || !m_Camera)
		{
			SwitchOff(owner);
			return;
		}

		vector transform[4];
		Math3D.AnglesToMatrix(Vector(180, -m_fDown, 0), transform);
		transform[3] = m_vPosition;
		m_Camera.SetTransform(transform);
		m_Camera.Index = CAMERA;
		m_Camera.FreeFly = false;
		world.SetCameraVerticalFOV(CAMERA, m_fFov);
		world.SetCameraNearPlane(CAMERA, 0.05);
		world.SetCameraFarPlane(CAMERA, 300);
		owner.AddChild(m_Camera, -1, EAddChildFlags.AUTO_TRANSFORM);

		target.SetWorld(world, CAMERA);
		target.SetResolutionScale(m_fResolution, m_fResolution);
		m_wTexture.SetRenderTarget(owner);

		// always set: another vehicle may have left its effect on this camera
		world.SetCameraPostProcessEffect(CAMERA, THERMAL_PRIORITY, PostProcessEffectType.ThermalImaging, m_sThermalMaterial);
		// exposure as in the game's own cameras: without it the picture is far too dark. The thermal picture has its own brightness
		ResourceName exposure;
		if (m_sThermalMaterial.IsEmpty())
			exposure = SCR_NV2DSightsComponentClass.DEFAULT_HDR_EFFECT_MATERIAL;
		world.SetCameraPostProcessEffect(CAMERA, SCR_NV2DSightsComponentClass.HDR_PRIORITY, PostProcessEffectType.HDR, exposure);
		if (m_fDim > 0)
			Cover(new Color(0, 0, 0, m_fDim), 10);

		ImageWidget overlay;
		if (!m_sOverlay.IsEmpty())
			overlay = Cover(Color.White, 11);
		if (overlay)
			overlay.LoadImageTexture(0, m_sOverlay);
	}

	//------------------------------------------------------------------------------------------------
	//! Area over the whole picture
	protected ImageWidget Cover(Color color, int order)
	{
		ImageWidget area = ImageWidget.Cast(GetGame().GetWorkspace().CreateWidget(WidgetType.ImageWidgetTypeID, WidgetFlags.VISIBLE | WidgetFlags.IGNORE_CURSOR | WidgetFlags.STRETCH | WidgetFlags.BLEND, color, order, m_wTexture));
		if (!area)
			return null;

		FrameSlot.SetAnchorMin(area, 0, 0);
		FrameSlot.SetAnchorMax(area, 1, 1);
		FrameSlot.SetOffsets(area, 0, 0, 0, 0);
		return area;
	}

	//------------------------------------------------------------------------------------------------
	protected void SwitchOff(IEntity owner)
	{
		if (m_wTexture && owner)
			m_wTexture.RemoveRenderTarget(owner);

		if (m_Camera && !m_Camera.IsDeleted())
		{
			if (owner)
				owner.RemoveChild(m_Camera);
			delete m_Camera;
		}

		if (m_wRoot)
			m_wRoot.RemoveFromHierarchy();

		m_wTexture = null;
		m_wRoot = null;
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Check);

		// the vehicle is gone already, only the picture and the camera are left to remove
		SwitchOff(null);
		super.OnDelete(owner);
	}
}
