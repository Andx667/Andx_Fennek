[ComponentEditorProps(category: "Andx/Fennek", description: "Live picture of sensor and weapon station on the consoles")]
class Andx_FennekConsoleScreenComponentClass : ScriptComponentClass
{
}

//! Shows on the console what the sensor or the weapon station sees, with the camera and the zoom that are set in its sight. The sensor also works on the tripod.
//! Drawing the world twice costs frames, so it only runs for the player at this console and not while they look through the sight.
//! The picture is an own small model in front of the printed one: the driver's screen on the vehicle is a render target too.
class Andx_FennekConsoleScreenComponent : ScriptComponent
{
	[Attribute(defvalue: "{EF091399D840192D}UI/layouts/Sights/PictureInPictureSightsLayout.layout", uiwidget: UIWidgets.ResourceNamePicker, desc: "Layout with the widgets RTTexture0 and RenderTarget0", params: "layout")]
	protected ResourceName m_sLayout;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Model of the commander's picture, in the coordinates of the vehicle", params: "et")]
	protected ResourceName m_sSensorScreen;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Model of the gunner's picture, in the coordinates of the vehicle", params: "et")]
	protected ResourceName m_sWeaponScreen;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Cross in the middle", params: "edds")]
	protected ResourceName m_sReticle;

	[Attribute(defvalue: "0.4", uiwidget: UIWidgets.EditBox, desc: "Share of the screen resolution used for the picture")]
	protected float m_fResolution;

	[Attribute(defvalue: "2500", uiwidget: UIWidgets.EditBox, desc: "Range of view in metres")]
	protected float m_fView;

	[Attribute("0.82", UIWidgets.EditBox, desc: "How much the thermal picture is darkened, 0 to 1. The effect is much brighter than the cabin")]
	protected float m_fThermalDim;

	[Attribute("0.4", UIWidgets.EditBox, desc: "The same for the other cameras, so that the text can be read in front of the sky")]
	protected float m_fDim;

	[Attribute("0.92", UIWidgets.EditBox, desc: "The same for the day camera at night. Its exposure adapts to any darkness, so the console would show more than the sight")]
	protected float m_fDarkDim;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Exposure and colour of the night sight on the console", params: "emat")]
	protected ResourceName m_sNightMaterial;

	protected static const int CAMERA = 10; // 9 is the reversing camera
	protected static const int INTERVAL = 200;

	protected Widget m_wRoot;
	protected RTTextureWidget m_wTexture;
	protected ImageWidget m_wDim;
	protected ImageWidget m_wDark;
	protected TextWidget m_wCamera;
	protected TextWidget m_wZoom;
	protected TextWidget m_wDirection;
	protected ScriptCamera m_Camera;
	protected IEntity m_Screen;
	protected IEntity m_Lens;
	protected Andx_FennekSightComponent m_Sight;

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (GetGame().InPlayMode() && RplSession.Mode() != RplMode.Dedicated)
			GetGame().GetCallqueue().CallLater(Check, INTERVAL, true, owner);
	}

	//------------------------------------------------------------------------------------------------
	bool IsOn()
	{
		return m_wRoot != null;
	}

	//------------------------------------------------------------------------------------------------
	protected void Check(IEntity owner)
	{
		if (!owner)
			return;

		Andx_FennekSightComponent sight = Andx_FennekSightComponent.FindUsed(SCR_PlayerController.GetLocalControlledEntity());
		if (!sight || sight.GetOwner().GetRootParent() != owner || sight.IsSightADSActive())
		{
			if (m_wRoot)
				SwitchOff();
			return;
		}

		// the sensor has moved to the tripod or back, or is gone
		if (m_wRoot && (!m_Camera || m_Lens != sight.GetLens()))
			SwitchOff();

		if (!m_wRoot)
			SwitchOn(owner, sight);

		if (m_wRoot)
			Refresh(sight);
	}

	//------------------------------------------------------------------------------------------------
	protected void SwitchOn(IEntity owner, Andx_FennekSightComponent sight)
	{
		m_wRoot = GetGame().GetWorkspace().CreateWidgets(m_sLayout);
		if (!m_wRoot)
			return;

		ResourceName screen = m_sWeaponScreen;
		if (sight.IsObserver())
			screen = m_sSensorScreen;

		BaseWorld world = owner.GetWorld();
		m_wTexture = RTTextureWidget.Cast(m_wRoot.FindAnyWidget("RTTexture0"));
		RenderTargetWidget target = RenderTargetWidget.Cast(m_wRoot.FindAnyWidget("RenderTarget0"));
		m_Camera = ScriptCamera.Cast(GetGame().SpawnEntity(ScriptCamera, world));
		m_Screen = GetGame().SpawnEntityPrefabLocal(Resource.Load(screen), world);
		m_Lens = sight.GetLens();
		if (!m_wTexture || !target || !m_Camera || !m_Screen || !m_Lens)
		{
			SwitchOff();
			return;
		}

		owner.AddChild(m_Screen, -1);

		// on the bone of the lens, so that it moves with the sensor or the weapon
		vector mount[4];
		sight.GetLensMount(mount);
		m_Camera.SetTransform(mount);
		m_Camera.Index = CAMERA;
		m_Camera.FreeFly = false;
		world.SetCameraNearPlane(CAMERA, 0.05);
		world.SetCameraFarPlane(CAMERA, m_fView);
		m_Lens.AddChild(m_Camera, m_Lens.GetAnimation().GetBoneIndex(sight.GetLensBone()), EAddChildFlags.AUTO_TRANSFORM);

		target.SetWorld(world, CAMERA);
		target.SetResolutionScale(m_fResolution, m_fResolution);
		m_wTexture.SetRenderTarget(m_Screen);

		m_wDim = Cover(Color.Black, 10);
		ImageWidget cross = Cover(Color.FromRGBA(170, 255, 150, 255), 11);
		if (cross)
			cross.LoadImageTexture(0, m_sReticle);

		m_wDark = Cover(Color.Black, 12);
		m_wCamera = Line(0.05, 0.07, 0);
		m_wZoom = Line(0.95, 0.07, 1);
		m_wDirection = Line(0.05, 0.93, 0);
	}

	//------------------------------------------------------------------------------------------------
	//! Camera, zoom and direction can change at any time
	protected void Refresh(Andx_FennekSightComponent sight)
	{
		BaseWorld world = m_Camera.GetWorld();
		if (sight != m_Sight)
		{
			m_Sight = sight;
			sight.SetConsoleEffects(world, CAMERA, m_sNightMaterial);
			m_wCamera.SetText(sight.GetCameraName());
		}

		world.SetCameraVerticalFOV(CAMERA, sight.GetPictureFov());
		m_wZoom.SetText(Math.Round(sight.GetSelectedZoom()).ToString() + "x");
		m_wDark.SetVisible(!sight.HasSignal());

		if (sight.IsThermalOnConsole())
			m_wDim.SetOpacity(m_fThermalDim);
		else if (sight.IsNightSight())
			m_wDim.SetOpacity(m_fDim);
		else
			m_wDim.SetOpacity(Math.Lerp(m_fDarkDim, m_fDim, GetDaylight(world)));

		if (!sight.IsObserver())
		{
			m_wDirection.SetText(Math.Round(sight.GetSelectedRange()).ToString() + " m");
			return;
		}

		vector camera[4];
		m_Camera.GetWorldTransform(camera);
		int azimuth = Math.Repeat(camera[2].ToYaw() + 0.5, 360);
		if (sight.HasSignal())
			m_wDirection.SetText("AZ " + azimuth.ToString(3));
		else
			m_wDirection.SetText("NO SIGNAL");
	}

	//------------------------------------------------------------------------------------------------
	//! \return 0 at night, 1 by day, in between during the hour around sunrise and sunset
	protected float GetDaylight(BaseWorld baseWorld)
	{
		ChimeraWorld world = ChimeraWorld.CastFrom(baseWorld);
		if (!world || !world.GetTimeAndWeatherManager())
			return 1;

		float sunrise, sunset;
		TimeAndWeatherManagerEntity manager = world.GetTimeAndWeatherManager();
		if (!manager.GetSunriseHour(sunrise) || !manager.GetSunsetHour(sunset))
			return 1;

		float time = manager.GetTimeOfTheDay();
		return Math.Clamp(Math.Min(time - sunrise, sunset - time) + 0.5, 0, 1);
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
	//! Text at a place in the picture, 0 to 1. align: 0 begins there, 1 ends there
	protected TextWidget Line(float x, float y, float align)
	{
		TextWidget line = TextWidget.Cast(GetGame().GetWorkspace().CreateWidget(WidgetType.TextWidgetTypeID, WidgetFlags.VISIBLE | WidgetFlags.IGNORE_CURSOR, Color.FromRGBA(170, 255, 150, 255), 13, m_wTexture));
		if (!line)
			return null;

		FrameSlot.SetAnchor(line, x, y);
		FrameSlot.SetAlignment(line, align, 0.5);
		FrameSlot.SetPos(line, 0, 0);
		FrameSlot.SetSizeToContent(line, true);
		line.SetExactFontSize(40);
		line.SetShadow(12, ARGB(255, 0, 0, 0), 1);
		return line;
	}

	//------------------------------------------------------------------------------------------------
	protected void SwitchOff()
	{
		if (m_wTexture && m_Screen)
			m_wTexture.RemoveRenderTarget(m_Screen);

		if (m_Camera && !m_Camera.IsDeleted())
			delete m_Camera;

		if (m_Screen && !m_Screen.IsDeleted())
			delete m_Screen;

		if (m_wRoot)
			m_wRoot.RemoveFromHierarchy();

		m_wTexture = null;
		m_wRoot = null;
		m_Lens = null;
		m_Sight = null;
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Check);

		SwitchOff();
		super.OnDelete(owner);
	}
}
